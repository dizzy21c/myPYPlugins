from tqcenter import tq
import pandas as pd
tq.initialize(__file__)

gp_val = tq.get_gpjy_value(
        stock_list=['000048.SZ'],
        # field_list=['GP1','GP2','GP3','GP4','GP5'],
        field_list=['GP4'],
        start_time='19900101',
        end_time='20261231')
print(pd.DataFrame(gp_val['000048.SZ']['GP4']))
