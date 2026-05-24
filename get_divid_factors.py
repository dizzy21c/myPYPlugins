from tqcenter import tq
import pandas as pd
from datetime import datetime  

print(datetime.now(), "new")     
tq.initialize(__file__)
print(datetime.now(), "new-data12")
# divid_factors = tq.get_divid_factors(
#         stock_code='688318.SH',
#         start_time='',
#         end_time='')
# print(divid_factors)


def adjust_stock_data(
    stock_code: str,
    dividend_type: str = 'front',
    stock_data: pd.DataFrame = None,
    divid_factors: pd.DataFrame = None,
    context_stock_data: pd.DataFrame = None,
    start_time: str = '',
    end_time: str = '',
    count = 200,
    period = '1d'
) -> pd.DataFrame:
    """
    对未复权的原始股票数据进行复权调整。

    参数:
        stock_code: 股票代码，如 '688318.SH'
        dividend_type: 复权类型，'front' 前复权，'back' 后复权，'none' 不复权
        stock_data: 原始未复权K线数据（来自 formula_format_data，Date为索引），可空
        divid_factors: 预获取的除权除息数据（来自 get_divid_factors），可空
        context_stock_data: 历史上下文K线数据（用于除权日在 stock_data 范围之前的场景）
        start_time: 除权数据查询起始时间，默认为空表示全部
        end_time: 除权数据查询结束时间，默认为空表示到现在

    返回:
        复权后的 DataFrame（副本，不修改原数据）
        价格列 O/H/L/C 乘以累积因子，成交量和成交额不做调整

    算法参考: D:\\git\\quant\\tdxrs\\docs\\ADJUSTER_ALGORITHM.md
        除权除息日开盘参考价:
          P_ex = (P_close - D + P_rights × R_rights) / (1 + R_bonus + R_rights)
        前复权因子: factor = P_ex / P_close
        后复权因子: factor = P_close / P_ex
    """
    # 1. 获取市场数据（优先使用外部传入）
    if stock_data is None:
        test_md = tq.get_market_data(stock_list=[stock_code], count=count, period=period)
        format_md = tq.formula_format_data(test_md)
        stock_data = pd.DataFrame(format_md[stock_code])
    print("orgdata:", stock_data.head())
    print("orgdata:", stock_data.tail())

    dt = dividend_type.lower()
    if dt == 'none':
        return stock_data.copy()

    # 2. 获取除权除息数据（优先使用外部传入）
    if divid_factors is None:
        divid_factors = tq.get_divid_factors(
            stock_code=stock_code,
            start_time=start_time,
            end_time=end_time,
        )

    if divid_factors.empty:
        return stock_data.copy()

    # 过滤出除权除息事件（Type=1）
    divid_factors = divid_factors[divid_factors['Type'] == "1"]
    if divid_factors.empty:
        return stock_data.copy()

    divid_factors = divid_factors.sort_index()  # 按日期升序
    # print("df_factors:", divid_factors)
    # 3. 构建日期到因子的映射
    #    使用 close_before（事件前收盘价）计算前复权因子
    #    合并 stock_data 和 context_stock_data 用于查找 close_before
    if context_stock_data is not None:
        combined = pd.concat([context_stock_data, stock_data])
    else:
        combined = stock_data

    # 确保索引是日期字符串格式 (YYYYMMDD)
    def to_date_key(idx):
        if isinstance(idx, pd.Timestamp):
            return idx.strftime('%Y%m%d')
        return str(idx).replace('-', '')[:8]

    combined_dates = [to_date_key(d) for d in combined['Date']]
    combined_close = combined['Close'].values

    factor_map = {}  # date_key -> factor

    for date_idx in divid_factors.index:
        date_key = to_date_key(date_idx)
        # print("date_key:", date_key)
        # 在 combined 中找日期 < date_key 的最后一条记录的收盘价
        close_before = None
        for i, dk in enumerate(combined_dates):
            if dk < date_key:
                close_before = combined_close[i]
            else:
                break

        if close_before is None or close_before <= 0:
            continue

        row = divid_factors.loc[date_idx]

        # 字段单位转换（与 tdxrs 算法一致）
        # Bonus: 元/10股 -> 元/股
        # ShareBonus: 股/10股 -> 比例
        # Allotment: 股/10股 -> 比例
        # AllotPrice: 元/股（直接使用）
        div_per_share = row['Bonus'] / 10.0
        bonus_ratio = row['ShareBonus'] / 10.0
        rights_ratio = row['Allotment'] / 10.0
        rights_price = row['AllotPrice']  # 配股价，元/股

        # 前复权因子: factor = P_ex / P_close
        denominator = close_before * (1.0 + bonus_ratio + rights_ratio)
        if denominator == 0:
            continue
        numerator = close_before - div_per_share + rights_price * rights_ratio
        factor = numerator / denominator

        factor_map[date_key] = factor
    
    if not factor_map:
        return stock_data.copy()

    # 3. 准备 stock_data 的日期列表（升序）
    bar_dates = [to_date_key(d) for d in stock_data['Date']]
    bar_keys = [int(d) for d in bar_dates]  # 整数便于比较

    # 4. 应用复权
    df_result = stock_data.copy()
    price_cols = ['Open', 'High', 'Low', 'Close']

    print("factor_map:", factor_map)

    if dt == 'front':
        # 前复权: 从最新到最旧遍历，累积 date > bar.date 的因子
        # bar.date < evt_date 的事件才对 bar 生效
        sorted_event_keys = sorted(factor_map.keys(), reverse=True)  # 降序
        event_idx = 0
        cumulative = 1.0
        n_events = len(sorted_event_keys)

        for i in range(len(bar_dates) - 1, -1, -1):  # 从最新到最旧
            bar_key = bar_keys[i]
            while event_idx < n_events:
                evt_key = int(sorted_event_keys[event_idx])
                if evt_key > bar_key:
                    cumulative *= factor_map[sorted_event_keys[event_idx]]
                    event_idx += 1
                else:
                    break

            if abs(cumulative - 1.0) > 1e-10:
                for col in price_cols:
                    if col in df_result.columns:
                        df_result.iloc[i, df_result.columns.get_loc(col)] = round(
                            df_result.iloc[i, df_result.columns.get_loc(col)] * cumulative, 3
                        )

    elif dt == 'back':
        # 后复权: 从最旧到最新遍历，累积 date <= bar.date 的因子(1/factor)
        sorted_event_keys = sorted(factor_map.keys())  # 升序
        event_idx = 0
        cumulative = 1.0
        n_events = len(sorted_event_keys)

        for i in range(len(bar_dates)):
            bar_key = bar_keys[i]
            while event_idx < n_events:
                evt_key = int(sorted_event_keys[event_idx])
                if evt_key <= bar_key:
                    cumulative *= (1.0 / factor_map[sorted_event_keys[event_idx]])
                    event_idx += 1
                else:
                    break

            if abs(cumulative - 1.0) > 1e-10:
                for col in price_cols:
                    if col in df_result.columns:
                        df_result.iloc[i, df_result.columns.get_loc(col)] = round(
                            df_result.iloc[i, df_result.columns.get_loc(col)] * cumulative, 3
                        )

    return df_result


if __name__ == '__main__':
    stock_code = '000001.SZ'
    start_time = '19900101'


    # 预获取市场数据和除权因子
    test_md = tq.get_market_data(stock_list=[stock_code], count=300, period='1d')
    format_md = tq.formula_format_data(test_md)
    stock_data = pd.DataFrame(format_md[stock_code])

    divid_factors = tq.get_divid_factors(stock_code=stock_code, start_time=start_time, end_time='')

    # 将预获取的数据传入函数
    start_t = datetime.now()
    adjusted = adjust_stock_data(stock_code, 'front', stock_data=stock_data, divid_factors=divid_factors)
    end_t = datetime.now()
    print(datetime.now(), 'get_dataE spent:{}'.format((end_t - start_t)))
    print(datetime.now(), "new-data", adjusted)

