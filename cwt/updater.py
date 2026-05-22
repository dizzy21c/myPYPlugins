"""
财务数据自动更新器
支持全量更新、增量更新、定时更新
"""

import os
import sys
import time
import logging
import threading
from typing import Dict, List, Optional, Any
from datetime import datetime, date, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed

from .database import ClickHouseDB
from .fetcher import FinancialDataFetcher
from .fields import COMMON_FINANCIAL_FIELDS, ALL_FINANCIAL_FIELDS

logger = logging.getLogger(__name__)


class FinancialDataUpdater:
    """
    财务数据自动更新器

    用法:
        # 初始化
        updater = FinancialDataUpdater()

        # 首次全量下载
        updater.full_update()

        # 增量更新（只更新最新数据）
        updater.incremental_update()

        # 定时更新
        updater.schedule_update(hour=17, minute=30)  # 每天17:30自动更新
    """

    def __init__(self,
                 ch_config: Optional[Dict[str, Any]] = None,
                 fetcher_config: Optional[Dict[str, Any]] = None):
        """
        Args:
            ch_config: ClickHouse 配置
            fetcher_config: Fetcher 配置
        """
        self.db = ClickHouseDB(ch_config or {})
        self.fetcher = FinancialDataFetcher(
            **(fetcher_config or {})
        )
        self._update_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._last_update_time: Optional[datetime] = None

    # ---------------------- 初始化 ----------------------

    def init_database(self):
        """初始化数据库和表结构"""
        logger.info("初始化数据库...")
        self.db.init_all_tables()
        logger.info("数据库初始化完成")

    # ---------------------- 全量更新 ----------------------

    def full_update(self,
                    include_bj: bool = True,
                    field_list: Optional[List[str]] = None,
                    start_time: str = '',
                    end_time: str = '',
                    report_type: str = 'report_time',
                    ) -> Dict[str, Any]:
        """
        全量更新所有A股的专业财务数据

        Args:
            include_bj: 是否包含北交所
            field_list: 字段列表，默认全部字段
            start_time: 开始时间 YYYYMMDD
            end_time: 结束时间 YYYYMMDD
            report_type: 'report_time' / 'announce_time'

        Returns:
            更新统计 {'stocks': N, 'records': M, 'failed': K}
        """
        logger.info("=" * 60)
        logger.info("开始全量更新A股专业财务数据")
        start = datetime.now()

        # 初始化数据库
        self.init_database()

        # 获取股票列表
        stock_list = self.fetcher.get_all_a_stock_codes(include_bj=include_bj)
        logger.info(f"待更新股票数量: {len(stock_list)}")

        fields = field_list or COMMON_FINANCIAL_FIELDS
        total = len(stock_list)
        success_count = 0
        fail_count = 0
        total_records = 0
        failed_codes = []

        for idx, code in enumerate(stock_list):
            try:
                t0 = time.time()
                # 获取财务数据
                data = self.fetcher.get_financial_data(
                    stock_list=[code],
                    field_list=fields,
                    start_time=start_time,
                    end_time=end_time,
                    report_type=report_type,
                )

                if code in data and not data[code].empty:
                    count = self.db.save_financial_data_df(code, data[code])
                    total_records += count
                    success_count += 1
                    logger.info(f"[{idx+1}/{total}] {code} -> {count}条 "
                                f"({time.time()-t0:.1f}s)")
                else:
                    fail_count += 1
                    failed_codes.append(code)

            except Exception as e:
                logger.warning(f"[{idx+1}/{total}] {code} 失败: {e}")
                fail_count += 1
                failed_codes.append(code)

            # 每500只股票打印进度
            if (idx + 1) % 500 == 0:
                elapsed = (datetime.now() - start).total_seconds()
                logger.info(f"进度: {idx+1}/{total} | "
                            f"成功: {success_count} | "
                            f"失败: {fail_count} | "
                            f"耗时: {elapsed:.0f}s")

            # 每只股票间隔 0.3s，避免频率过高
            time.sleep(0.3)

        elapsed = (datetime.now() - start).total_seconds()
        self._last_update_time = datetime.now()

        summary = {
            'total': total,
            'success': success_count,
            'failed': fail_count,
            'failed_codes': failed_codes,
            'total_records': total_records,
            'elapsed_seconds': elapsed,
        }

        logger.info("=" * 60)
        logger.info(f"全量更新完成!")
        logger.info(f"  总股票数: {total}")
        logger.info(f"  成功: {success_count}")
        logger.info(f"  失败: {fail_count}")
        logger.info(f"  总记录数: {total_records}")
        logger.info(f"  耗时: {elapsed:.0f}秒 ({elapsed/60:.1f}分钟)")
        logger.info("=" * 60)

        return summary

    # ---------------------- 增量更新 ----------------------

    def incremental_update(self,
                           include_bj: bool = True,
                           field_list: Optional[List[str]] = None,
                           days_back: int = 90,
                           report_type: str = 'announce_time',
                           ) -> Dict[str, Any]:
        """
        增量更新 - 只获取最近一段时间的数据

        Args:
            include_bj: 是否包含北交所
            field_list: 字段列表
            days_back: 回溯天数
            report_type: 'announce_time' 适合增量更新(按公告日期)

        Returns:
            更新统计
        """
        end_time = datetime.now().strftime('%Y%m%d')
        start_time = (datetime.now() - timedelta(days=days_back)).strftime('%Y%m%d')

        logger.info(f"增量更新: {start_time} ~ {end_time}")
        return self.full_update(
            include_bj=include_bj,
            field_list=field_list,
            start_time=start_time,
            end_time=end_time,
            report_type=report_type,
        )

    def update_single_stock(self,
                             stock_code: str,
                             field_list: Optional[List[str]] = None,
                             start_time: str = '',
                             end_time: str = '',
                             report_type: str = 'announce_time',
                             ) -> Dict[str, Any]:
        """
        更新单只股票的数据

        Args:
            stock_code: 股票代码，如 '600519.SH'
            field_list: 字段列表
            start_time: 开始时间
            end_time: 结束时间
            report_type: 筛选类型

        Returns:
            {'records': N, 'success': bool}
        """
        fields = field_list or COMMON_FINANCIAL_FIELDS
        logger.info(f"更新单只股票: {stock_code}")

        start = datetime.now()
        self.init_database()

        data = self.fetcher.get_financial_data(
            stock_list=[stock_code],
            field_list=fields,
            start_time=start_time,
            end_time=end_time,
            report_type=report_type,
        )

        if stock_code in data and not data[stock_code].empty:
            count = self.db.save_financial_data_df(stock_code, data[stock_code])
            elapsed = (datetime.now() - start).total_seconds()
            logger.info(f"{stock_code}: 保存 {count} 条记录 ({elapsed:.1f}s)")
            return {'records': count, 'success': True, 'elapsed': elapsed}
        else:
            return {'records': 0, 'success': False, 'elapsed': 0}

    # ---------------------- 基础财务数据更新 ----------------------

    def update_base_info(self,
                          stock_list: Optional[List[str]] = None,
                          include_bj: bool = True,
                          ) -> Dict[str, Any]:
        """
        更新基础财务数据

        Args:
            stock_list: 股票代码列表，None表示所有A股
            include_bj: 是否包含北交所
        """
        if stock_list is None:
            stock_list = self.fetcher.get_all_a_stock_codes(include_bj=include_bj)

        self.init_database()
        logger.info(f"开始更新基础财务数据，共 {len(stock_list)} 只股票")

        success = 0
        fail = 0

        for idx, code in enumerate(stock_list):
            try:
                data = self.fetcher.get_base_info([code])
                if code in data:
                    self.db.save_base_info(code, data[code])
                    success += 1
            except Exception as e:
                logger.warning(f"{code}: {e}")
                fail += 1

            if (idx + 1) % 100 == 0:
                logger.info(f"进度: {idx+1}/{len(stock_list)}")

            time.sleep(0.2)

        logger.info(f"基础财务数据更新完成: 成功 {success}, 失败 {fail}")
        return {'total': len(stock_list), 'success': success, 'failed': fail}

    # ---------------------- 除权除息数据更新 ----------------------

    def update_dividend_data(self,
                              stock_list: List[str],
                              years: int = 5,
                              ) -> Dict[str, Any]:
        """
        更新除权除息数据

        Args:
            stock_list: 股票代码列表
            years: 回溯年份数
        """
        end_time = datetime.now().strftime('%Y%m%d')
        start_year = datetime.now().year - years
        start_time = f"{start_year}0101"

        self.init_database()
        logger.info(f"更新除权除息数据: {start_time} ~ {end_time}")

        success = 0
        fail = 0

        for code in stock_list:
            try:
                data = self.fetcher.get_dividend_data(code, start_time, end_time)
                if data:
                    self.db.save_dividend_data(code, data)
                    success += 1
            except Exception as e:
                logger.warning(f"{code}: {e}")
                fail += 1
            time.sleep(0.3)

        return {'total': len(stock_list), 'success': success, 'failed': fail}

    # ---------------------- 状态查询 ----------------------

    def get_status(self) -> Dict[str, Any]:
        """获取更新状态"""
        status = self.db.get_all_status()
        status['last_update_time'] = self._last_update_time
        status['updater_running'] = self._update_thread is not None and self._update_thread.is_alive()
        return status

    def print_status(self):
        """打印状态"""
        print("\n" + "=" * 50)
        print("财务数据更新器状态")
        print("=" * 50)

        for table, info in self.get_status().items():
            if isinstance(info, dict):
                print(f"\n表: {info.get('table', table)}")
                print(f"  存在: {info.get('exists', False)}")
                print(f"  记录数: {info.get('row_count', 0):,}")
                print(f"  股票数: {info.get('stocks', 0):,}")
                print(f"  最后更新: {info.get('last_update', 'N/A')}")

        print(f"最后更新: {self._last_update_time or '从未更新'}")
        print("=" * 50 + "\n")

    # ---------------------- 定时更新 ----------------------

    def schedule_update(self,
                        hour: int = 17,
                        minute: int = 30,
                        update_type: str = 'incremental',
                        **kwargs):
        """
        设置定时自动更新

        Args:
            hour: 更新小时(24小时制)
            minute: 更新分钟
            update_type: 'incremental' / 'full'
            **kwargs: 传递给 update 方法的参数
        """
        import schedule
        import time as time_module

        interval_desc = f"每天 {hour:02d}:{minute:02d}"

        def job():
            logger.info(f"[定时任务] {interval_desc} 开始执行 {update_type} 更新")
            try:
                if update_type == 'full':
                    self.full_update(**kwargs)
                else:
                    self.incremental_update(**kwargs)
                logger.info(f"[定时任务] {interval_desc} 更新完成")
            except Exception as e:
                logger.error(f"[定时任务] 更新失败: {e}")

        # 取消之前的定时任务
        self.stop_schedule()

        # 设置新任务
        schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(job)

        self._stop_event.clear()
        self._update_thread = threading.Thread(
            target=self._run_schedule_loop,
            name='financial-updater-scheduler',
            daemon=True,
        )
        self._update_thread.start()
        logger.info(f"定时更新已设置: {interval_desc}")

    def _run_schedule_loop(self):
        """定时任务循环"""
        import schedule
        import time as time_module

        while not self._stop_event.is_set():
            schedule.run_pending()
            time_module.sleep(30)

    def stop_schedule(self):
        """停止定时更新"""
        self._stop_event.set()
        if self._update_thread and self._update_thread.is_alive():
            self._update_thread.join(timeout=5)
        logger.info("定时更新已停止")

    # ---------------------- 上下文管理 ----------------------

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.stop_schedule()
        self.db.close()
        self.fetcher.close()

    # ---------------------- 一键更新入口 ----------------------

    def update_all(self,
                   include_bj: bool = True,
                   financial_fields: Optional[List[str]] = None,
                   ) -> Dict[str, Any]:
        """
        一键更新所有数据（基础财务 + 专业财务 + 除权数据）

        Args:
            include_bj: 是否包含北交所
            financial_fields: 专业财务数据字段列表

        Returns:
            更新统计
        """
        results = {}

        # 1. 基础财务数据
        logger.info(">>> 步骤1: 更新基础财务数据")
        results['base_info'] = self.update_base_info(include_bj=include_bj)

        # 2. 专业财务数据(增量)
        logger.info(">>> 步骤2: 更新专业财务数据(近2年)")
        results['financial'] = self.full_update(
            include_bj=include_bj,
            field_list=financial_fields,
            start_time=(datetime.now() - timedelta(days=730)).strftime('%Y%m%d'),
            end_time='',
            report_type='announce_time',
        )

        # 3. 除权除息数据
        logger.info(">>> 步骤3: 更新除权除息数据")
        all_stocks = self.fetcher.get_all_a_stock_codes(include_bj=include_bj)
        results['dividend'] = self.update_dividend_data(all_stocks, years=5)

        self._last_update_time = datetime.now()
        logger.info(">>> 全部更新完成!")
        return results
