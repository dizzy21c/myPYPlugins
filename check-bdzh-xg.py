from tqcenter import tq
import pandas as pd
# import clickhouse_connect
from libClickhouse import ClickHouseClient
from mootdx.quotes import Quotes
clientTdx = Quotes.factory(market='std', multithread=True, heartbeat=True)

client = ClickHouseClient()

client.

print("✅ 数据导入 ClickHouse 成功！")
