import numpy as np
import pandas as pd
from tqcenter import tq
from tqcenter import tqconst
import time
import json

"""
    查询历史K线数据并保存到ClickHouse
    使用时请确保已经启动通达信客户端并登录
"""

# ClickHouse 配置
CLICKHOUSE_CONFIG = {
    'host': 'localhost',
    'port': 18123,
    'database': 'quantdb',
    'username': 'default',
    'password': '123456',
    'table_name': 'stock_kline'
}


def save_to_clickhouse(df, config):
    """保存DataFrame到ClickHouse数据库"""
    import clickhouse_connect

    # 确保是 DataFrame 且包含数据
    if df is None:
        print("没有数据需要保存 (df is None)")
        return

    # 转换为标准 DataFrame
    df_save = pd.DataFrame(df)
    print(f"DataFrame shape: {df_save.shape}")

    if df_save.empty:
        print("没有数据需要保存 (DataFrame is empty)")
        return

    # 重置索引，确保是 0, 1, 2... 顺序
    df_save = df_save.reset_index(drop=True)

    # 将所有值转换为 Python 原生字符串（clickhouse_connect String 类型要求）
    def to_str(val):
        if pd.isna(val):
            return ''
        return str(val)

    for col in df_save.columns:
        df_save[col] = df_save[col].apply(to_str)

    print(f"转换后的 DataFrame:")
    print(df_save.head())

    # 连接到 ClickHouse
    client = clickhouse_connect.get_client(
        host=config['host'],
        port=config['port'],
        username=config['username'],
        password=config['password'],
        database=config['database']
    )

    # 创建表（如果不存在）
    table_name = config['table_name']
    client.command(f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            Open String,
            VolInStock String,
            Low String,
            ForwardFactor String,
            Close String,
            Amount String,
            High String,
            Volume String,
            StockCode String
        ) ENGINE = MergeTree()
        ORDER BY (StockCode)
    """)

    # 插入数据
    client.insert_df(table_name, df_save)

    row_count = len(df_save)
    print(f"成功保存 {row_count} 条数据到 ClickHouse 表 {table_name}")
    client.close()

"""
    参数设置
"""
codes = ["688318.SH"]  # 股票代码：6位数 + 市场后缀（.SH/.SZ/.JJ等）
start_time = "20250101"  # 开始时间：YYYYMMDD 或 YYYYMMDDHHMMSS
end_time = "20250601"    # 结束时间：YYYYMMDD 或 YYYYMMDDHHMMSS
period = '1d'            # K线周期：1d/1w/1m/5m/15m/30m/60m等
dividend_type = 'none'   # 复权类型：none-不复权，front-前复权，back-后复权
count = 100             # 每只股票取的数据量

# 初始化
tq.initialize(__file__)

# 获取K线数据
# field_list 可以筛选返回字段，默认返回全部字段
# 比如 field_list=['Open','Close'] 就是只取开盘价和收盘价
# 开高低收单位为元，成交量单位为手，成交额单位为万元
df = tq.get_market_data(
    field_list=[],           # 空列表返回全部字段
    stock_list=codes,
    start_time=start_time,
    end_time=end_time,
    count=count,
    dividend_type=dividend_type,
    period=period,
    fill_data=True           # 是否填充数据
)

print("df-keys:", df.keys())
print("df type:", type(df))

# 将 df 转换为 DataFrame（按列方式构建）
df2 = pd.DataFrame()
for key in df.keys():
    df2[key] = df[key]

print(f"df2 shape: {df2.shape}")
print(f"df2 columns: {df2.columns.tolist()}")
print(f"df2 dtypes:\n{df2.dtypes}")


print(df2.tail())

print("=" * 50)
print(f"股票代码: {codes}")
print(f"时间范围: {start_time} ~ {end_time}")
print(f"K线周期: {period}")
print(f"复权类型: {dividend_type}")
print("=" * 50)

# 转换为 DataFrame 并展示
if df2 is not None and not df2.empty:
    # 确保数据按时间排序
    df_display = df2.copy()
    if 'Date' in df_display.columns:
        df_display = df_display.sort_values('Date').reset_index(drop=True)

    # 设置显示选项
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    pd.set_option('display.max_colwidth', 20)
    pd.set_option('display.float_format', '{:.4f}'.format)

    print(df_display.to_string(index=True))
    print("=" * 50)
    print(f"共获取 {len(df_display)} 条K线数据")

    # 保存到 ClickHouse
    try:
        # 添加股票代码列
        df2['StockCode'] = codes[0]
        # print("lasst-df2", df2.tail())
        save_to_clickhouse(df2, CLICKHOUSE_CONFIG)
    except ImportError:
        print("请先安装 clickhouse-connect: pip install clickhouse-connect")
    except Exception as e:
        print(f"保存到ClickHouse失败: {e}")

# 关闭连接
tq.close()