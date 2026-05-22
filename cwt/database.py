"""
ClickHouse 数据库操作层
支持自动建表、数据插入、增量更新、数据查询
"""

import os
import re
import time
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, date
from pathlib import Path

import pandas as pd
import clickhouse_connect

from .fields import FIELD_NAME_MAP, get_field_name

logger = logging.getLogger(__name__)


class ClickHouseDB:
    """ClickHouse 数据库操作封装"""

    # 默认配置
    DEFAULT_CONFIG = {
        'host': 'localhost',
        'port': 18123,
        'database': 'quantdb',
        'username': 'default',
        'password': '123456',
    }

    # 专业财务数据表
    TABLE_FINANCIAL = 'stock_financial_data'
    # 基础财务数据表
    TABLE_BASE = 'stock_base_info'
    # 除权除息数据表
    TABLE_DIVIDEND = 'stock_dividend_data'
    # 股票列表表
    TABLE_STOCK_LIST = 'stock_list'
    # 更新记录表(用于增量更新)
    TABLE_UPDATE_LOG = 'update_log'

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化数据库连接

        Args:
            config: ClickHouse连接配置，参考 DEFAULT_CONFIG
        """
        self.config = {**self.DEFAULT_CONFIG, **(config or {})}
        self._client: Optional[Any] = None

    # ---------------------- 连接管理 ----------------------

    @property
    def client(self) -> Any:
        """获取或创建连接"""
        if self._client is None:
            self._client = self._connect()
        return self._client

    def _connect(self) -> Any:
        """建立连接"""
        try:
            client = clickhouse_connect.get_client(
                host=self.config['host'],
                port=self.config['port'],
                username=self.config['username'],
                password=self.config['password'],
                database=self.config['database'],
            )
            logger.info(f"成功连接到 ClickHouse: {self.config['host']}:{self.config['port']}")
            return client
        except Exception as e:
            logger.error(f"连接 ClickHouse 失败: {e}")
            raise

    def close(self):
        """关闭连接"""
        if self._client:
            self._client.close()
            self._client = None
            logger.info("ClickHouse 连接已关闭")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    # ---------------------- 基础设施 ----------------------

    def database_exists(self, db_name: str = '') -> bool:
        """检查数据库是否存在"""
        db = db_name or self.config['database']
        result = self.client.command(f"EXISTS DATABASE {db}")
        return result > 0

    def create_database(self, db_name: Optional[str] = None):
        """创建数据库"""
        db = db_name or self.config['database']
        self.client.command(f"CREATE DATABASE IF NOT EXISTS {db}")
        logger.info(f"数据库 '{db}' 就绪")

    def table_exists(self, table_name: str) -> bool:
        """检查表是否存在"""
        result = self.client.command(f"EXISTS TABLE {table_name}")
        return result > 0

    def drop_table(self, table_name: str):
        """删除表"""
        self.client.command(f"DROP TABLE IF EXISTS {table_name}")
        logger.info(f"已删除表: {table_name}")

    def get_row_count(self, table_name: str) -> int:
        """获取表行数"""
        try:
            result = self.client.command(f"SELECT count() FROM {table_name}")
            return int(result.strip())
        except Exception:
            return 0

    # ---------------------- 建表 ----------------------

    def init_all_tables(self):
        """初始化所有需要的表"""
        self.create_database()
        self._create_financial_table()
        self._create_base_info_table()
        self._create_dividend_table()
        self._create_stock_list_table()
        self._create_update_log_table()
        logger.info("所有表初始化完成")

    def _create_financial_table(self):
        """创建专业财务数据表"""
        if self.table_exists(self.TABLE_FINANCIAL):
            logger.info(f"表 {self.TABLE_FINANCIAL} 已存在，跳过创建")
            return

        self.client.command(f"""
            CREATE TABLE IF NOT EXISTS {self.TABLE_FINANCIAL} (
                stock_code    String,
                report_date    String,
                announce_date  String,
                Fn001 String, Fn002 String, Fn003 String, Fn004 String,
                Fn005 String, Fn006 String, Fn007 String, Fn008 String,
                Fn009 String, Fn010 String, Fn011 String, Fn012 String,
                Fn013 String, Fn014 String, Fn015 String, Fn016 String,
                Fn017 String, Fn018 String, Fn019 String, Fn020 String,
                Fn021 String, Fn022 String, Fn023 String, Fn024 String,
                Fn025 String, Fn026 String, Fn027 String, Fn028 String,
                Fn029 String, Fn030 String, Fn031 String, Fn032 String,
                Fn033 String, Fn034 String, Fn035 String, Fn036 String,
                Fn037 String, Fn038 String, Fn039 String, Fn040 String,
                Fn041 String, Fn042 String, Fn043 String, Fn044 String,
                Fn045 String, Fn046 String, Fn047 String, Fn048 String,
                Fn049 String, Fn050 String, Fn051 String, Fn052 String,
                Fn053 String, Fn054 String, Fn055 String, Fn056 String,
                Fn057 String, Fn058 String, Fn059 String, Fn060 String,
                Fn061 String, Fn062 String, Fn063 String, Fn064 String,
                Fn065 String, Fn066 String, Fn067 String,
                Fn100 String, Fn101 String, Fn102 String, Fn103 String,
                Fn104 String, Fn105 String, Fn106 String,
                update_time    String
            ) ENGINE = MergeTree()
            ORDER BY (stock_code, report_date)
        """)
        logger.info(f"表 {self.TABLE_FINANCIAL} 创建完成")

    def _create_base_info_table(self):
        """创建基础财务数据表"""
        if self.table_exists(self.TABLE_BASE):
            logger.info(f"表 {self.TABLE_BASE} 已存在，跳过创建")
            return

        self.client.command(f"""
            CREATE TABLE IF NOT EXISTS {self.TABLE_BASE} (
                stock_code     String,
                stock_name     String,
                J_zgb   String,
                J_ltag   String,
                J_zczb   String,
                J_ldzc   String,
                J_gdzc   String,
                J_wxzc   String,
                J_cqtz   String,
                J_fz     String,
                J_ldfz   String,
                J_cqfz   String,
                J_zbgjj  String,
                J_wfp    String,
                J_yyly   String,
                J_yysr   String,
                J_jlr    String,
                J_lrze   String,
                ActiveCapital String,
                TotalEquity   String,
                update_time   String
            ) ENGINE = MergeTree()
            ORDER BY stock_code
        """)
        logger.info(f"表 {self.TABLE_BASE} 创建完成")

    def _create_dividend_table(self):
        """创建除权除息数据表"""
        if self.table_exists(self.TABLE_DIVIDEND):
            logger.info(f"表 {self.TABLE_DIVIDEND} 已存在，跳过创建")
            return

        # self.client.command(f"""
        #     CREATE TABLE IF NOT EXISTS {self.TABLE_DIVIDEND} (
        #         stock_code  String,
        #         Date        String,
        #         Type        String,
        #         红利        String,
        #         送股        String,
        #         配股        String,
        #         配股价      String,
        #         增发        String,
        #         update_time String
        #     ) ENGINE = MergeTree()
        #     ORDER BY (stock_code, Date)
        # """)
        self.client.command(f"""
            CREATE TABLE IF NOT EXISTS {self.TABLE_DIVIDEND} (
                stock_code  String,
                Date        String,
                Type        String,
                CashDividend        String,
                BonusShares        String,
                RightsIssue        String,
                RightsIssuePrice      String,
                Spo        String,
                update_time String
            ) ENGINE = MergeTree()
            ORDER BY (stock_code, Date)
        """)
        logger.info(f"表 {self.TABLE_DIVIDEND} 创建完成")

    def _create_stock_list_table(self):
        """创建股票列表表"""
        if self.table_exists(self.TABLE_STOCK_LIST):
            logger.info(f"表 {self.TABLE_STOCK_LIST} 已存在，跳过创建")
            return

        self.client.command(f"""
            CREATE TABLE IF NOT EXISTS {self.TABLE_STOCK_LIST} (
                stock_code   String,
                market       String,
                list_type    String,
                update_time  String
            ) ENGINE = MergeTree()
            ORDER BY (stock_code, market)
        """)
        logger.info(f"表 {self.TABLE_STOCK_LIST} 创建完成")

    def _create_update_log_table(self):
        """创建更新日志表"""
        if self.table_exists(self.TABLE_UPDATE_LOG):
            logger.info(f"表 {self.TABLE_UPDATE_LOG} 已存在，跳过创建")
            return

        self.client.command(f"""
            CREATE TABLE IF NOT EXISTS {self.TABLE_UPDATE_LOG} (
                id           UInt64 DEFAULT 0,
                table_name   String,
                stock_code   String,
                record_count UInt32,
                start_time   String,
                end_time     String,
                status       String,
                error_msg    String,
                update_time  String
            ) ENGINE = MergeTree()
            ORDER BY (table_name, stock_code)
        """)
        logger.info(f"表 {self.TABLE_UPDATE_LOG} 创建完成")

    # ---------------------- 数据插入 ----------------------

    @staticmethod
    def _to_str(val) -> str:
        """将值转为字符串"""
        if pd.isna(val):
            return ''
        if isinstance(val, (date, datetime)):
            return val.strftime('%Y-%m-%d') if len(str(val)) == 10 else str(val)
        return str(val)

    @staticmethod
    def _sanitize_col(col: str) -> str:
        """清理列名，移除非法字符"""
        return re.sub(r'[^a-zA-Z0-9_]', '', col)

    def _df_to_clickhouse_format(self, df: pd.DataFrame,
                                  extra_cols: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """将DataFrame转换为ClickHouse格式"""
        df = pd.DataFrame(df)
        if df.empty:
            return df

        df = df.reset_index(drop=True)

        # 清理列名
        df.columns = [self._sanitize_col(str(c)) for c in df.columns]

        # 转换所有值为字符串
        for col in df.columns:
            df[col] = df[col].apply(self._to_str)

        # 添加额外列
        if extra_cols:
            for k, v in extra_cols.items():
                df[self._sanitize_col(k)] = self._to_str(v)

        return df

    def insert_data(self, table_name: str, df: pd.DataFrame,
                    extra_cols: Optional[Dict[str, Any]] = None):
        """
        插入数据到指定表

        Args:
            table_name: 表名
            df: DataFrame数据
            extra_cols: 额外添加的列
        """
        if df is None or df.empty:
            logger.warning(f"没有数据需要插入表 {table_name}")
            return 0

        df_fmt = self._df_to_clickhouse_format(df, extra_cols)
        self.client.insert_df(table_name, df_fmt)
        count = len(df_fmt)
        logger.info(f"成功插入 {count} 条数据到表 {table_name}")
        return count

    # ---------------------- 专业财务数据 ----------------------

    def save_financial_data(self, stock_code: str, data: Dict[str, List]) -> int:
        """
        保存单只股票的专业财务数据

        Args:
            stock_code: 股票代码
            data: tq.get_financial_data 返回的 {'Value': {...}} 字典

        Returns:
            插入的行数
        """
        if not data or 'Value' not in data:
            logger.warning(f"{stock_code}: 无财务数据")
            return 0

        value = data['Value']
        if not value:
            return 0

        # 检查各字段长度一致性
        lengths = {k: len(v) for k, v in value.items()}
        if len(set(lengths.values())) > 1:
            min_len = min(lengths.values())
            value = {k: v[:min_len] for k, v in value.items()}
            logger.warning(f"{stock_code}: 字段长度不一致，已截断至 {min_len}")

        df = pd.DataFrame(value)
        df['stock_code'] = stock_code
        df['update_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        return self.insert_data(self.TABLE_FINANCIAL, df)

    def save_financial_data_df(self, stock_code: str, df: pd.DataFrame) -> int:
        """保存DataFrame格式的专业财务数据"""
        if df is None or df.empty:
            return 0
        df = df.copy()
        df['stock_code'] = stock_code
        df['update_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        return self.insert_data(self.TABLE_FINANCIAL, df)

    # ---------------------- 基础财务数据 ----------------------

    def save_base_info(self, stock_code: str, data: Dict) -> int:
        """
        保存基础财务数据

        Args:
            stock_code: 股票代码
            data: tq.get_stock_info 返回的字典
        """
        if not data:
            logger.warning(f"{stock_code}: 无基础财务数据")
            return 0

        df = pd.DataFrame([data])
        df['stock_code'] = stock_code
        df['update_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        return self.insert_data(self.TABLE_BASE, df)

    # ---------------------- 除权除息数据 ----------------------

    def save_dividend_data(self, stock_code: str, data: Dict) -> int:
        """保存除权除息数据"""
        if not data or 'Value' not in data:
            return 0

        value = data['Value']
        if not value:
            return 0

        df = pd.DataFrame(value)
        df['stock_code'] = stock_code
        df['update_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        return self.insert_data(self.TABLE_DIVIDEND, df)

    # ---------------------- 查询 ----------------------

    def query(self, sql: str) -> pd.DataFrame:
        """执行SQL查询并返回DataFrame"""
        try:
            result = self.client.query(sql)
            df = result.result_set.to_pandas()
            return df
        except Exception as e:
            logger.error(f"查询失败: {e}")
            raise

    def get_latest_report_date(self, stock_code: str) -> Optional[str]:
        """获取某股票最新的报表日期"""
        try:
            result = self.client.command(
                f"SELECT report_date FROM {self.TABLE_FINANCIAL} "
                f"WHERE stock_code = '{stock_code}' "
                f"ORDER BY report_date DESC LIMIT 1"
            )
            result = result.strip()
            return result if result else None
        except Exception:
            return None

    def get_all_stock_codes(self, table_name: str = TABLE_FINANCIAL) -> List[str]:
        """获取已入库的股票代码列表"""
        try:
            result = self.client.query(
                f"SELECT DISTINCT stock_code FROM {table_name}"
            )
            return [r[0] for r in result.result_rows]
        except Exception:
            return []

    def get_update_status(self, table_name: str) -> Dict[str, Any]:
        """获取表的更新状态"""
        info = {
            'table': table_name,
            'exists': self.table_exists(table_name),
            'row_count': 0,
            'stocks': 0,
            'last_update': None,
        }
        if info['exists']:
            info['row_count'] = self.get_row_count(table_name)
            try:
                result = self.client.query(
                    f"SELECT count(DISTINCT stock_code), max(update_time) "
                    f"FROM {table_name}"
                )
                row = result.result_rows[0]
                info['stocks'] = int(row[0]) if row[0] else 0
                info['last_update'] = row[1]
            except Exception:
                pass
        return info

    # ---------------------- 增量更新 ----------------------

    def log_update(self, table_name: str, stock_code: str,
                   record_count: int, status: str = 'success',
                   error_msg: str = '', start_time: str = '', end_time: str = ''):
        """记录更新日志"""
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        df = pd.DataFrame([{
            'table_name': table_name,
            'stock_code': stock_code,
            'record_count': str(record_count),
            'start_time': start_time or now,
            'end_time': end_time or now,
            'status': status,
            'error_msg': error_msg,
            'update_time': now,
        }])
        try:
            self.insert_data(self.TABLE_UPDATE_LOG, df)
        except Exception as e:
            logger.warning(f"记录更新日志失败: {e}")

    def get_all_status(self) -> Dict[str, Dict]:
        """获取所有表的状态"""
        tables = [
            self.TABLE_FINANCIAL,
            self.TABLE_BASE,
            self.TABLE_DIVIDEND,
            self.TABLE_STOCK_LIST,
        ]
        return {t: self.get_update_status(t) for t in tables}
