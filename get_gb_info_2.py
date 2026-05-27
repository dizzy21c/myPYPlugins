from tqcenter import tq
import pandas as pd
tq.initialize(__file__)
date_list = ['20251205','20251208','20251209','20260422','20260423','20260424','20260427','20260428','20260429']
count = 9

date_list = ['19941101','19941101','20260424','20260427','20260428','20260429']
count = 6

gb_info = tq.get_gb_info(stock_code = '000048.SZ', date_list=date_list, count=count)
print(pd.DataFrame(gb_info))
