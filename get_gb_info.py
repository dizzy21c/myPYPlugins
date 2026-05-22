from tqcenter import tq
import pandas as pd
tq.initialize(__file__)

trade_dates = tq.get_trading_dates(market = 'SH', start_time = '19900101', end_time = '', count = 10000)
# print(trade_dates[:10])

gb_info = tq.get_gb_info(stock_code = '600000.SH', date_list=['19900101'], count=1)
# gb_info = tq.get_gb_info(stock_code = '600000.SH', start_date='19901110', end_date='')
df = pd.DataFrame(gb_info)
print(gb_info)
print(df)

# from tqcenter import tq
# tq.initialize(__file__)
# gb_info_date = tq.get_gb_info_by_date(stock_code='688318.SH', start_date='20260101', end_date='')
# print(gb_info_date)

