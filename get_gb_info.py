from datetime import datetime, timedelta

from tqcenter import tq
import pandas as pd
from libClickhouse import ClickHouseClient

tq.initialize(__file__)


def get_workdays(start_date0: str, start_date: str, end_date: str) -> list:
    """生成 start_date 到 end_date 之间的所有工作日（周一至周五）"""
    start = datetime.strptime(start_date, '%Y%m%d')
    end = datetime.strptime(end_date, '%Y%m%d')
    workdays = [start_date0]
    current = start
    while current <= end:
        if current.weekday() < 5:  # Monday=0, Friday=4
            workdays.append(current.strftime('%Y%m%d'))
        current += timedelta(days=1)
    return workdays


def get_and_save_gb_info(
    market: str = '5',
    table_name: str = 'gb_info',
    batch_size: int = 100,
    test_mode: bool = False,
):
    """
    批量获取股票股本变化数据并保存到 ClickHouse。

    参数:
        market: 股票市场代码，'5' 沪市，'0' 深市，默认 '5'
        table_name: ClickHouse 表名，默认 'gb_info'
        batch_size: 每多少只股票打印一次进度，默认 100
        test_mode: 测试模式，仅处理前10只股票
    """
    client = ClickHouseClient()

    # 建表（AppendWrite 模式，仅追加不删）
    client.new_table(table_name, client.get_schema_gb_info(table_name), drop=False)

    stock_list = tq.get_stock_list(market)
    if test_mode:
        stock_list = stock_list[:10]
        print(f"测试模式：仅处理前 {len(stock_list)} 只股票")
    total = len(stock_list)
    print(f"共 {total} 只股票，开始获取股本数据...")

    # 获取每只股票已保存的最新日期和最新股本（增量模式）
    code_last_date = {}
    code_last_gb = {}
    result = client.get_data(f"SELECT code, max(gb_date), argMax(Zgb, gb_date), argMax(Ltgb, gb_date) FROM {table_name} GROUP BY code")
    if result:
        for row in result:
            code_last_date[row[0]] = row[1]
            code_last_gb[row[0]] = (row[2], row[3])  # (Zgb, Ltgb)
        print(f"增量模式：{len(code_last_date)} 只股票已有数据")

    field_list = ['Name', 'J_start', 'tdx_dycode', 'tdx_dyname', 'rs_hycode_sim', 'rs_hyname', 'blockzscode', 'underly_setcode', 'underly_code']

    all_data = []
    for i, stock_code in enumerate(stock_list):
        code = stock_code[:6]

        fdc = tq.get_stock_info(stock_code=stock_code, field_list=field_list)
        start_date = fdc['J_start']

        if not start_date or len(start_date) != 8 or not start_date.isdigit():
            print(f"[{i+1}/{total}] {stock_code} 无上市日期或日期无效({start_date})，跳过")
            continue

        # 增量起始日期和上条股本：已有数据则从最后一次日期之后开始查
        query_start = start_date
        if code in code_last_date:
            cutoff = code_last_date[code]
            if cutoff:
                if hasattr(cutoff, 'to_pydatetime'):
                    cutoff = cutoff.to_pydatetime()
                query_start = pd.to_datetime(cutoff).strftime('%Y%m%d')
                # 增量从下一天开始，避免重复
                query_start_dt = datetime.strptime(query_start, '%Y%m%d') + timedelta(days=1)
                query_start = query_start_dt.strftime('%Y%m%d')

        today = datetime.today().strftime('%Y%m%d')
        # 确保 query_start 格式正确
        if not query_start or len(query_start) != 8 or not query_start.isdigit():
            print(f"[{i+1}/{total}] {stock_code} 起始日期无效({query_start})，跳过")
            continue
        workdays = get_workdays(start_date, query_start, today)
        if not workdays:
            print(f"[{i+1}/{total}] {stock_code} 无新数据")
            continue

        # 按批次处理（每批100天）
        BATCH_SIZE = 100
        # 初始化为数据库中该股票最后一条的股本，确保跨批次去重连续
        prev_zgb = code_last_gb.get(code, (None, None))[0]
        prev_ltgb = code_last_gb.get(code, (None, None))[1]
        stock_data = []

        for j in range(0, len(workdays), BATCH_SIZE):
            batch_dates = workdays[j:j+BATCH_SIZE]
            ## TODO get_gb_info 存在bug，必须传入一个没有变化的历史数据。否则会出现数据异常
            gb_info = tq.get_gb_info(stock_code=stock_code, date_list=batch_dates, count=len(batch_dates))
            if gb_info:
                for idx, date in enumerate(batch_dates):
                    if idx == 0:
                        continue
                    info = gb_info[idx] if idx < len(gb_info) else {}
                    zgb = info.get('Zgb')
                    ltgb = info.get('Ltgb')
                    # 去重：只有 Zgb 或 Ltgb 与前一天不同时才保留
                    if zgb != prev_zgb or ltgb != prev_ltgb:
                        info['code'] = code
                        info['gb_date'] = date
                        stock_data.append(info)
                        prev_zgb = zgb
                        prev_ltgb = ltgb

        if stock_data:
            all_data.extend(stock_data)
            print(f"[{i+1}/{total}] {stock_code} 完成，新增 {len(stock_data)} 条记录")
        else:
            print(f"[{i+1}/{total}] {stock_code} 无变化数据")

        if (i + 1) % batch_size == 0:
            print(f"累计处理 {i+1}/{total} 只股票")

    if not all_data:
        print("没有可保存的股本数据")
        return

    df_all = pd.DataFrame(all_data)

    # gb_date 转成 datetime
    def to_date(val):
        try:
            return pd.to_datetime(val)
        except Exception:
            return pd.NaT

    df_all['gb_date'] = df_all['gb_date'].apply(to_date)
    df_all = df_all[df_all['gb_date'].notna()]

    # 选需要的列
    cols = ['code', 'gb_date', 'Zgb', 'Ltgb']
    cols = [c for c in cols if c in df_all.columns]
    df_all = df_all[cols]

    print(f"共 {len(df_all)} 条股本记录，准备写入 ClickHouse...")
    client.insert_data(table_name, df_all)
    print(f"[OK] Write complete, total {len(df_all)} records")


if __name__ == '__main__':
    get_and_save_gb_info(market='5', table_name='gb_info_sh', test_mode=False)