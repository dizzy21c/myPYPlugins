"""
数据获取器 - 通过通达信接口获取A股财务数据
"""

import time
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

from .fields import (
    COMMON_FINANCIAL_FIELDS, ALL_FINANCIAL_FIELDS,
    BASE_STOCK_FIELDS, GPJY_FIELDS, DIVID_FIELDS,
    get_field_name, get_fn_fields,
)

logger = logging.getLogger(__name__)


class FinancialDataFetcher:
    """
    财务数据获取器
    封装 tqcenter.tq 的各项接口，提供批量获取能力
    """

    # 默认超时(ms)
    DEFAULT_TIMEOUT = 15000

    def __init__(self, batch_size: int = 50, max_workers: int = 4,
                 retry_times: int = 3, retry_delay: float = 2.0):
        """
        Args:
            batch_size: 批量获取时每批股票数量
            max_workers: 并行线程数
            retry_times: 失败重试次数
            retry_delay: 重试间隔(秒)
        """
        self.batch_size = batch_size
        self.max_workers = max_workers
        self.retry_times = retry_times
        self.retry_delay = retry_delay
        self._tq = None

    # ---------------------- TQ 初始化 ----------------------

    def _get_tq(self):
        """延迟初始化 tq"""
        if self._tq is None:
            from tqcenter import tq
            # 获取调用者文件路径
            import sys
            frame = sys._getframe(1)
            caller_file = frame.f_code.co_filename
            tq.initialize(caller_file)
            self._tq = tq
        return self._tq

    def _call(self, func, *args, stock_code: str = '', **kwargs):
        """带重试的调用"""
        last_error = None
        for i in range(self.retry_times):
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                last_error = e
                logger.warning(f"{stock_code or func.__name__} 第{i+1}次失败: {e}")
                if i < self.retry_times - 1:
                    time.sleep(self.retry_delay)
        logger.error(f"{stock_code or func.__name__} 重试{self.retry_times}次后仍失败: {last_error}")
        return {} if 'data' not in str(func) else {}

    # ---------------------- 股票列表 ----------------------

    def get_all_a_stock_codes(self, include_bj: bool = True) -> List[str]:
        """
        获取所有A股股票代码

        Args:
            include_bj: 是否包含北交所

        Returns:
            股票代码列表，如 ['600000.SH', '000001.SZ', ...]
        """
        tq = self._get_tq()

        codes = []
        # 上证主板
        codes += tq.get_stock_list(list_type=7) or []
        # 深证主板
        codes += tq.get_stock_list(list_type=8) or []
        # 创业板
        codes += tq.get_stock_list(list_type=51) or []
        # 科创板
        codes += tq.get_stock_list(list_type=52) or []
        if include_bj:
            # 北交所
            codes += tq.get_stock_list(list_type=53) or []

        # 去重
        seen = set()
        unique = []
        for c in codes:
            if c not in seen:
                seen.add(c)
                unique.append(c)

        logger.info(f"获取到 {len(unique)} 只A股股票")
        return unique

    def get_stock_list_by_type(self, list_type: int) -> List[str]:
        """按类型获取股票列表"""
        tq = self._get_tq()
        codes = tq.get_stock_list(list_type=list_type) or []
        logger.info(f"类型{list_type} 获取到 {len(codes)} 只股票")
        return codes

    # ---------------------- 专业财务数据 ----------------------

    def get_financial_data(self,
                           stock_list: List[str],
                           field_list: Optional[List[str]] = None,
                           start_time: str = '',
                           end_time: str = '',
                           report_type: str = 'report_time',
                           batch_size: Optional[int] = None,
                           ) -> Dict[str, pd.DataFrame]:
        """
        批量获取专业财务数据

        Args:
            stock_list: 股票代码列表
            field_list: 字段列表，默认 COMMON_FINANCIAL_FIELDS
            start_time: 开始时间 YYYYMMDD
            end_time: 结束时间 YYYYMMDD
            report_type: 'report_time'(按截止日期) / 'announce_time'(按公告日期)
            batch_size: 批次大小，默认使用实例配置

        Returns:
            {stock_code: DataFrame}
        """
        tq = self._get_tq()
        fields = field_list or COMMON_FINANCIAL_FIELDS
        batch = batch_size or self.batch_size
        results = {}

        total = len(stock_list)
        logger.info(f"开始获取 {total} 只股票的专业财务数据")

        for i in range(0, total, batch):
            batch_codes = stock_list[i:i + batch]
            logger.info(f"批次 {i//batch + 1}: 获取 {len(batch_codes)} 只股票 "
                        f"({i+1}~{min(i+batch, total)})")

            for code in batch_codes:
                data = self._call(
                    tq.get_financial_data,
                    stock_list=[code],
                    field_list=fields,
                    start_time=start_time,
                    end_time=end_time,
                    report_type=report_type,
                    stock_code=code,
                )

                if data and code in data:
                    results[code] = data[code]

            time.sleep(0.5)  # 避免请求过快

        logger.info(f"专业财务数据获取完成: {len(results)}/{total} 只成功")
        return results

    def get_financial_data_by_date(self,
                                    stock_list: List[str],
                                    year: int = 0,
                                    mmdd: int = 0,
                                    field_list: Optional[List[str]] = None,
                                    ) -> Dict[str, pd.DataFrame]:
        """
        按指定日期获取专业财务数据

        Args:
            stock_list: 股票代码列表
            year: 年份，0表示最近一期
            mmdd: 月日，如 0630 表示中报，1231 表示年报
            field_list: 字段列表
        """
        tq = self._get_tq()
        fields = field_list or COMMON_FINANCIAL_FIELDS
        results = {}

        for code in stock_list:
            data = self._call(
                tq.get_financial_data_by_date,
                stock_list=[code],
                field_list=fields,
                year=year,
                mmdd=mmdd,
                stock_code=code,
            )
            if data and code in data:
                results[code] = data[code]

        return results

    def get_financial_data_for_all_stocks(self,
                                           field_list: Optional[List[str]] = None,
                                           start_time: str = '',
                                           end_time: str = '',
                                           include_bj: bool = True,
                                           ) -> Dict[str, pd.DataFrame]:
        """
        获取所有A股的专业财务数据（全量）

        Args:
            field_list: 字段列表
            start_time: 开始时间
            end_time: 结束时间
            include_bj: 是否包含北交所

        Returns:
            {stock_code: DataFrame}
        """
        codes = self.get_all_a_stock_codes(include_bj=include_bj)
        return self.get_financial_data(
            stock_list=codes,
            field_list=field_list,
            start_time=start_time,
            end_time=end_time,
        )

    # ---------------------- 基础财务数据 ----------------------

    def get_base_info(self,
                       stock_list: List[str],
                       field_list: Optional[List[str]] = None,
                       ) -> Dict[str, Dict]:
        """
        批量获取基础财务数据（不需要下载专业财务数据）

        Args:
            stock_list: 股票代码列表
            field_list: 字段列表

        Returns:
            {stock_code: {field: value}}
        """
        tq = self._get_tq()
        results = {}

        for code in stock_list:
            data = self._call(
                tq.get_stock_info,
                stock_code=code,
                field_list=field_list or [],
            )
            if data:
                results[code] = data

        logger.info(f"基础财务数据获取完成: {len(results)}/{len(stock_list)} 只成功")
        return results

    # ---------------------- 除权除息数据 ----------------------

    def get_dividend_data(self,
                          stock_code: str,
                          start_time: str = '',
                          end_time: str = '',
                          ) -> Dict:
        """
        获取除权除息数据

        Args:
            stock_code: 股票代码
            start_time: 开始时间 YYYYMMDD
            end_time: 结束时间 YYYYMMDD
        """
        tq = self._get_tq()
        return self._call(
            tq.get_divid_factors,
            stock_code=stock_code,
            start_time=start_time,
            end_time=end_time,
        )

    def get_dividend_data_batch(self,
                                 stock_list: List[str],
                                 start_time: str = '',
                                 end_time: str = '',
                                 ) -> Dict[str, Dict]:
        """批量获取除权除息数据"""
        results = {}
        for code in stock_list:
            data = self.get_dividend_data(code, start_time, end_time)
            if data:
                results[code] = data
        return results

    # ---------------------- 股票交易数据 ----------------------

    def get_gpjy_data(self,
                       stock_list: List[str],
                       field_list: Optional[List[str]] = None,
                       start_time: str = '',
                       end_time: str = '',
                       ) -> Dict[str, pd.DataFrame]:
        """
        获取股票交易数据

        Args:
            stock_list: 股票代码列表
            field_list: 字段列表，如 GP1-GP10
            start_time: YYYYMMDD
            end_time: YYYYMMDD
        """
        tq = self._get_tq()
        fields = field_list or GPJY_FIELDS
        results = {}

        for code in stock_list:
            data = self._call(
                tq.get_gpjy_value,
                stock_list=[code],
                field_list=fields,
                start_time=start_time,
                end_time=end_time,
                stock_code=code,
            )
            if data and code in data:
                value = data[code]
                if isinstance(value, dict) and 'Value' in value:
                    results[code] = pd.DataFrame(value['Value'])
                elif isinstance(value, dict):
                    results[code] = pd.DataFrame([value])
                elif isinstance(value, list):
                    results[code] = pd.DataFrame(value)

        return results

    # ---------------------- 市场快照 ----------------------

    def get_market_snapshot(self,
                              stock_code: str,
                              field_list: Optional[List[str]] = None,
                              ) -> Dict:
        """获取市场快照数据"""
        tq = self._get_tq()
        return self._call(
            tq.get_market_snapshot,
            stock_code=stock_code,
            field_list=field_list or [],
        )

    # ---------------------- 批量获取（带进度） ----------------------

    def fetch_with_progress(self,
                             stock_list: List[str],
                             data_type: str = 'financial',
                             **kwargs) -> Dict[str, Any]:
        """
        带进度的批量获取

        Args:
            stock_list: 股票代码列表
            data_type: 'financial'(专业财务) / 'base'(基础财务) / 'dividend'(除权)
            **kwargs: 传递给具体获取方法的参数

        Returns:
            {'total': N, 'success': M, 'failed': K, 'data': {...}}
        """
        results = {}
        failed = []
        total = len(stock_list)

        for idx, code in enumerate(stock_list):
            try:
                if data_type == 'financial':
                    data = self.get_financial_data([code], **kwargs)
                    results.update(data)
                elif data_type == 'base':
                    data = self.get_base_info([code], **kwargs)
                    results.update(data)
                elif data_type == 'dividend':
                    data = self.get_dividend_data(code, **kwargs)
                    if data:
                        results[code] = data
            except Exception as e:
                logger.warning(f"{code} 获取失败: {e}")
                failed.append(code)

            if (idx + 1) % 100 == 0:
                logger.info(f"进度: {idx+1}/{total} ({100*(idx+1)//total}%)")

        return {
            'total': total,
            'success': len(results),
            'failed': len(failed),
            'failed_codes': failed,
            'data': results,
        }

    def close(self):
        """关闭TQ连接"""
        if self._tq:
            try:
                self._tq.close()
            except Exception:
                pass
            self._tq = None
