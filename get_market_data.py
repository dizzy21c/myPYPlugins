from tqcenter import tq
tq.initialize(__file__)



df = tq.get_market_data(
        field_list=[],
        stock_list=['688318.SZ'],
        start_time='20260501',
        end_time='',
        count=1,
        dividend_type='none',
        period='1d',
        fill_data=True
    )
print(df)
