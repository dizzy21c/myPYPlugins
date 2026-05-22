import numpy as np 
import pandas as pd 
from tqcenter import tq
from tqcenter import tqconst

#初始化
tq.initialize(__file__) #所有策略连接通达信客户端都必须调用此函数进行初始化

refresh_cache = tq.refresh_cache()
print(refresh_cache)

refresh_kline = tq.refresh_kline(stock_list=['688318.SH'],period='1d')
print(refresh_kline)

divid_factors = tq.get_divid_factors(
        stock_code='688318.SH',
        start_time='',
        end_time='')
print(divid_factors)

market_snapshot = tq.get_market_snapshot(stock_code = '688318.SH', field_list=[])
print(market_snapshot)

df = tq.get_market_data(
        field_list=[],
        stock_list=['688318.SH'],#,'600519.SH','000001.SZ'],
        start_time='',
        end_time='',
        count=5,
        dividend_type='front',
        period='1d',
        fill_data=True
    )
print(df)
