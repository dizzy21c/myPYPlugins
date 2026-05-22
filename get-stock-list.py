from tqcenter import tq
import pandas as pd
# import clickhouse_connect
from libClickhouse import ClickHouseClient

client = ClickHouseClient()

tq.initialize(__file__)

def get_stock_list(market = '5'):
    stock_list = tq.get_stock_list(market)
    # print(stock_list)

# exit(0)
    field_list = ['Name', 'J_start', 'tdx_dycode', 'tdx_dyname', 'rs_hycode_sim', 'rs_hyname', 'blockzscode', 'underly_setcode', 'underly_code', '']

    cl = []
    for x in stock_list:
        fdc = tq.get_stock_info(stock_code=x, field_list=field_list)
        fdc['code'] = x
        cl.append(fdc)
        # print()
    df = pd.DataFrame(cl)
    # print(df.head())
    df.rename(columns={"Name":"name", "J_start":"listing_date"}, inplace=True)
    df['market'] = df.code.str[-2:]
    df.code = df.code.str[:6]
    # df.to_csv(r"D:\qa\git\tdx\A-stock-level1-dump\data\category.csv", index=False, encoding="utf-8-sig")
    # pd.to_csv('D:\qa\git\tdx\A-stock-level1-dump\datastock_list.csv')
    print(len(df))
    print(df.head())
    
    return df

    # stock_list2 = tq.get_stock_list('16',list_type=1)
    # print(stock_list2)

# exit(0)



# etf_info = "etf_list"
# client.new_table(etf_info, ClickHouseClient.stock_info_table_schema)

# ===================== 3. 插入到 ClickHouse =====================

# 插入（自动按列对应）
def read_import_data(table_info = 'stock_list', market = '5'):
    client.new_table(table_info, client.get_schema_code_list(table_info))
    client.insert_data(table_info, get_stock_list(market))

read_import_data('stock_list', '5')

read_import_data('index_list', '9')

read_import_data('block_list', '10')
read_import_data('block_qshy_list', '11')
read_import_data('block_gn_list', '12')
read_import_data('block_fg_list', '13')
read_import_data('block_dq_list', '14')
# read_import_data('block_yj1_list', '15')
read_import_data('block_yj1_list', '16')
read_import_data('block_yj2_list', '17')
read_import_data('block_yj3_list', '18')

read_import_data('REITs_list', '30')

read_import_data('etf_list', '31')

# read_import_data('etf2_list', '91')

# index_info = "index_list"
# client.new_table(index_info, ClickHouseClient.stock_info_table_schema)
# client.insert_data(stock_info, get_stock_list('5'))
# client.insert_data(stock_info, get_stock_list('5'))

print("✅ 数据导入 ClickHouse 成功！")
