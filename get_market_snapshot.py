from tqcenter import tq

tq.initialize(__file__)

market_snapshot = tq.get_market_snapshot(stock_code = '300523.SZ', field_list=[])
print(market_snapshot)
