#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CWT - A股专业财务数据自动下载更新工具
一键下载并保存A股财务数据到ClickHouse

使用方法:
    python main.py                          # 增量更新(默认)
    python main.py --full                    # 全量更新
    python main.py --stock 600519.SH         # 更新单只股票
    python main.py --status                  # 查看状态
    python main.py --init                    # 初始化数据库
    python main.py --schedule 17:30          # 定时更新(每天17:30)
    python main.py --base-info               # 仅更新基础财务数据
    python main.py --dividend                # 仅更新除权除息数据
    python main.py --fields Fn001,Fn002       # 指定字段
"""

import os
import sys
import logging
import argparse
from datetime import datetime

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cwt import (
    ClickHouseDB, FinancialDataFetcher, FinancialDataUpdater,
)
from cwt.fields import COMMON_FINANCIAL_FIELDS, ALL_FINANCIAL_FIELDS

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)
logger = logging.getLogger(__name__)


# ---------------------- ClickHouse 配置 ----------------------
CLICKHOUSE_CONFIG = {
    'host': 'localhost',
    'port': 18123,
    'database': 'quantdb',
    'username': 'default',
    'password': '123456',
}


def cmd_init(args):
    """初始化数据库"""
    logger.info("初始化数据库...")
    with ClickHouseDB(CLICKHOUSE_CONFIG) as db:
        db.init_all_tables()
    logger.info("数据库初始化完成!")


def cmd_status(args):
    """查看状态"""
    updater = FinancialDataUpdater(ch_config=CLICKHOUSE_CONFIG)
    updater.print_status()
    updater.db.close()


def cmd_full(args):
    """全量更新"""
    fields = _parse_fields(args.fields)

    updater = FinancialDataUpdater(ch_config=CLICKHOUSE_CONFIG)
    try:
        result = updater.full_update(
            include_bj=not args.no_bj,
            field_list=fields,
            start_time=args.start or '',
            end_time=args.end or '',
            report_type=args.report_type or 'report_time',
        )
        _print_result(result)
    finally:
        updater.db.close()


def cmd_incremental(args):
    """增量更新"""
    fields = _parse_fields(args.fields)

    updater = FinancialDataUpdater(ch_config=CLICKHOUSE_CONFIG)
    try:
        result = updater.incremental_update(
            include_bj=not args.no_bj,
            field_list=fields,
            days_back=args.days or 90,
            report_type=args.report_type or 'announce_time',
        )
        _print_result(result)
    finally:
        updater.db.close()


def cmd_single(args):
    """更新单只股票"""
    fields = _parse_fields(args.fields)
    stock_code = args.stock

    updater = FinancialDataUpdater(ch_config=CLICKHOUSE_CONFIG)
    try:
        result = updater.update_single_stock(
            stock_code=stock_code,
            field_list=fields,
            start_time=args.start or '',
            end_time=args.end or '',
            report_type=args.report_type or 'announce_time',
        )
        _print_result(result)
    finally:
        updater.db.close()


def cmd_base_info(args):
    """更新基础财务数据"""
    updater = FinancialDataUpdater(ch_config=CLICKHOUSE_CONFIG)
    try:
        result = updater.update_base_info(include_bj=not args.no_bj)
        _print_result(result)
    finally:
        updater.db.close()


def cmd_dividend(args):
    """更新除权除息数据"""
    updater = FinancialDataUpdater(ch_config=CLICKHOUSE_CONFIG)
    try:
        all_codes = updater.fetcher.get_all_a_stock_codes(include_bj=not args.no_bj)
        result = updater.update_dividend_data(all_codes, years=args.years or 5)
        _print_result(result)
    finally:
        updater.db.close()


def cmd_update_all(args):
    """一键更新"""
    fields = _parse_fields(args.fields)

    updater = FinancialDataUpdater(ch_config=CLICKHOUSE_CONFIG)
    try:
        result = updater.update_all(
            include_bj=not args.no_bj,
            financial_fields=fields,
        )
        for key, val in result.items():
            print(f"\n--- {key} ---")
            _print_result(val)
    finally:
        updater.db.close()


def cmd_schedule(args):
    """定时更新"""
    fields = _parse_fields(args.fields)
    hour, minute = map(int, args.time.split(':'))
    update_type = 'full' if args.full else 'incremental'

    kwargs = {
        'include_bj': not args.no_bj,
        'field_list': fields,
    }
    if update_type == 'full':
        if args.start:
            kwargs['start_time'] = args.start
        if args.end:
            kwargs['end_time'] = args.end
        kwargs['report_type'] = args.report_type or 'report_time'
    else:
        kwargs['days_back'] = args.days or 90
        kwargs['report_type'] = args.report_type or 'announce_time'

    updater = FinancialDataUpdater(ch_config=CLICKHOUSE_CONFIG)
    updater.schedule_update(hour=hour, minute=minute,
                              update_type=update_type, **kwargs)

    print(f"定时更新已设置: 每天 {hour:02d}:{minute:02d}")
    print("按 Ctrl+C 停止")

    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        updater.stop_schedule()
        print("\n定时更新已停止")


# ---------------------- 辅助函数 ----------------------

def _parse_fields(fields_str: str) -> list:
    """解析字段字符串"""
    if not fields_str:
        return COMMON_FINANCIAL_FIELDS
    if fields_str.lower() == 'all':
        return ALL_FINANCIAL_FIELDS
    return [f.strip() for f in fields_str.split(',') if f.strip()]


def _print_result(result: dict):
    """打印结果"""
    if not result:
        print("无结果")
        return
    for k, v in result.items():
        if k != 'failed_codes':
            print(f"  {k}: {v}")
    if result.get('failed_codes'):
        print(f"  失败股票: {result['failed_codes'][:10]}"
              f"{'...' if len(result['failed_codes']) > 10 else ''}")


# ---------------------- 主入口 ----------------------

def main():
    parser = argparse.ArgumentParser(
        description='CWT - A股专业财务数据自动下载更新工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py --init                       # 初始化数据库
  python main.py --status                     # 查看状态
  python main.py                               # 增量更新(默认)
  python main.py --full                        # 全量更新
  python main.py --stock 600519.SH            # 更新单只股票
  python main.py --fields Fn001,Fn002,Fn007   # 指定字段
  python main.py --schedule 17:30             # 每天17:30定时更新
  python main.py --base-info                  # 仅更新基础财务数据
  python main.py --dividend                   # 更新除权除息数据
  python main.py --all                         # 一键更新所有数据

字段说明:
  Fn001-006: 每股指标(每股收益,每股净资产,每股公积金,每股未分配利润,总股本,流通股本)
  Fn007-016: 利润相关(净利润,主营收入,利润总额,净资产收益率等)
  Fn017-026: 资产负债(总资产,总负债,负债比率,资本公积金等)
  Fn027-040: 现金流量与权益(经营现金流,股东权益等)
  Fn041-067: 偿债/营运/成长能力指标
  Fn100-106: 高频每股指标
        """,
    )

    parser.add_argument('--init', action='store_true',
                        help='初始化数据库')
    parser.add_argument('--status', action='store_true',
                        help='查看数据库状态')
    parser.add_argument('--full', action='store_true',
                        help='全量更新(所有A股)')
    parser.add_argument('--stock', type=str,
                        help='更新指定股票代码, 如 600519.SH')
    parser.add_argument('--fields', type=str,
                        help='指定字段, 逗号分隔, 如 Fn001,Fn002 或 all')
    parser.add_argument('--start', type=str,
                        help='开始时间 YYYYMMDD')
    parser.add_argument('--end', type=str,
                        help='结束时间 YYYYMMDD')
    parser.add_argument('--report-type', type=str,
                        choices=['report_time', 'announce_time'],
                        help='报表类型: report_time(截止日期)/announce_time(公告日期)')
    parser.add_argument('--days', type=int, default=90,
                        help='增量更新回溯天数 (默认90)')
    parser.add_argument('--no-bj', action='store_true',
                        help='不包含北交所股票')
    parser.add_argument('--base-info', action='store_true',
                        help='仅更新基础财务数据')
    parser.add_argument('--dividend', action='store_true',
                        help='仅更新除权除息数据')
    parser.add_argument('--dividend-years', dest='years', type=int, default=5,
                        help='除权除息数据回溯年数 (默认5年)')
    parser.add_argument('--all', action='store_true',
                        help='一键更新所有类型数据')
    parser.add_argument('--schedule', type=str,
                        help='定时更新, 格式 HH:MM, 如 17:30')
    parser.add_argument('--config', type=str,
                        help='ClickHouse配置文件路径(JSON格式)')

    args = parser.parse_args()

    # 加载自定义配置
    global CLICKHOUSE_CONFIG
    if args.config and os.path.exists(args.config):
        import json
        with open(args.config, 'r', encoding='utf-8') as f:
            CLICKHOUSE_CONFIG = json.load(f)
        logger.info(f"已加载配置: {args.config}")

    # 分发命令
    if args.init:
        cmd_init(args)
    elif args.status:
        cmd_status(args)
    elif args.full:
        cmd_full(args)
    elif args.stock:
        cmd_single(args)
    elif args.base_info:
        cmd_base_info(args)
    elif args.dividend:
        cmd_dividend(args)
    elif args.all:
        cmd_update_all(args)
    elif args.schedule:
        args.time = args.schedule
        cmd_schedule(args)
    else:
        cmd_incremental(args)


if __name__ == '__main__':
    main()
