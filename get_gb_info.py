from tqcenter import tq
import pandas as pd
tq.initialize(__file__)

trade_dates = tq.get_trading_dates(market = 'SH', start_time = '19900101', end_time = '', count = 10000)
# print(trade_dates[:10])

gb_info = tq.get_gb_info(stock_code = '600000.SH', date_list=['19901110','20250601'], count=2)
df = pd.DataFrame(gb_info)
print(gb_info)
print(df)
