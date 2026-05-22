from tqcenter import tq
tq.initialize(__file__)
divid_factors = tq.get_divid_factors(
        stock_code='600718.SH',
        start_time='',
        end_time='')
print(divid_factors)
