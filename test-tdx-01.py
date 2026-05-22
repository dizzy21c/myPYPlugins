import numpy as np
import pandas as pd
from tqcenter import tq
from tqcenter import tqconst
import time
import json

"""
    查询历史K线数据示例
    使用时请确保已经启动通达信客户端并登录
"""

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

print("=" * 50)
print(f"股票代码: {codes}")
print(f"时间范围: {start_time} ~ {end_time}")
print(f"K线周期: {period}")
print(f"复权类型: {dividend_type}")
print("=" * 50)

# 转换为 DataFrame 并展示
if df is not None and not df.empty:
    # 确保数据按时间排序
    df_display = df.copy()
    if 'Date' in df_display.columns:
        df_display = df_display.sort_values('Date').reset_index(drop=True)

    # 设置显示选项
    pd.set_option('display.max_columns', None)      # 显示所有列
    pd.set_option('display.width', None)            # 自动宽度
    pd.set_option('display.max_colwidth', 20)       # 列最大宽度
    pd.set_option('display.float_format', '{:.4f}'.format)  # 浮点数格式

    # 输出 DataFrame
    print(df_display.to_string(index=True))
    print("=" * 50)
    print(f"共获取 {len(df_display)} 条K线数据")
else:
    print("未获取到数据")

# 关闭连接
tq.close()