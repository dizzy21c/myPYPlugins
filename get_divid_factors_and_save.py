from tqcenter import tq
import pandas as pd
from libClickhouse import ClickHouseClient

tq.initialize(__file__)


def get_and_save_divid_factors(
    market: str = '5',
    table_name: str = 'divid_factors',
    batch_size: int = 100,
    test_mode: bool = False,
):
    """
    批量获取股票除权除息因子并保存到 ClickHouse。

    参数:
        market: 股票市场代码，'5' 沪市，'0' 深市，默认 '5'
        table_name: ClickHouse 表名，默认 'divid_factors'
        batch_size: 每多少只股票打印一次进度，默认 100
    """
    client = ClickHouseClient()

    # 建表（AppendWrite 模式，仅追加不删）
    client.new_table(table_name, client.get_schema_divid_factors(table_name), drop=False)

    stock_list = tq.get_stock_list(market)
    if test_mode:
        stock_list = stock_list[:10]
        print(f"测试模式：仅处理前 {len(stock_list)} 只股票")
    total = len(stock_list)
    print(f"共 {total} 只股票，开始获取除权因子...")

    # 获取每只股票已保存的最新除权日期（即使测试模式也要查，以免重复插入）
    code_last_date = {}
    result = client.get_data(f"SELECT code, max(ex_div_date) FROM {table_name} GROUP BY code")
    if result:
        code_last_date = {row[0]: row[1] for row in result}
        print(f"增量模式：{len(code_last_date)} 只股票已有数据")

    all_data = []
    for i, stock_code in enumerate(stock_list):
        code = stock_code[:6]
        # 增量起始日期：已有数据则从最后一次日期之后开始查，减少 API 返回量
        query_start = ''
        if code in code_last_date:
            cutoff = code_last_date[code]
            if cutoff:
                if hasattr(cutoff, 'to_pydatetime'):
                    cutoff = cutoff.to_pydatetime()
                query_start = pd.to_datetime(cutoff).strftime('%Y%m%d')

        try:
            df = tq.get_divid_factors(stock_code=stock_code, start_time=query_start, end_time='')
        except Exception as e:
            print(f"[{i+1}/{total}] {stock_code} 获取失败: {e}")
            continue

        if df.empty:
            print(f"[{i+1}/{total}] {stock_code} 无除权数据")
            continue

        # 仅保留 Type == "1" 的除权除息事件
        df = df[df['Type'] == "1"]
        if df.empty:
            continue

        df = df.reset_index()
        date_col = df.columns[0]  # reset_index 后原索引变成第一列
        df.rename(columns={date_col: 'ex_div_date'}, inplace=True)
        df['code'] = stock_code[:6]

        # ex_div_date 转成 datetime（ClickHouse Date 类型需要 datetime 对象）
        def to_date(val):
            try:
                return pd.to_datetime(val)
            except Exception:
                return pd.NaT

        df['ex_div_date'] = df['ex_div_date'].apply(to_date)
        # 过滤无效日期
        df = df[df['ex_div_date'].notna()]

        # 增量过滤：每只股票只保留 last_date 之后的新数据
        if code in code_last_date:
            cutoff = code_last_date[code]
            if cutoff:
                if hasattr(cutoff, 'to_pydatetime'):
                    cutoff = cutoff.to_pydatetime()
                df = df[df['ex_div_date'] > pd.to_datetime(cutoff)]

        if df.empty:
            continue

        # 选需要的列
        cols = ['code', 'ex_div_date', 'Bonus', 'ShareBonus', 'Allotment', 'AllotPrice', 'Type']
        df = df[[c for c in cols if c in df.columns]]

        all_data.append(df)

        if (i + 1) % batch_size == 0:
            print(f"[{i+1}/{total}] 已处理 {stock_code}，累计 {len(all_data)} 只股票有除权数据")

    if not all_data:
        print("没有可保存的除权数据")
        return

    df_all = pd.concat(all_data, ignore_index=True)
    print(f"共 {len(df_all)} 条除权记录，准备写入 ClickHouse...")
    client.insert_data(table_name, df_all)
    print(f"[OK] Write complete, total {len(df_all)} records")


if __name__ == '__main__':
    get_and_save_divid_factors(market='5', table_name='divid_factors_sh', test_mode=False)