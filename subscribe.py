from tqcenter import tq
import time
import json
tq.initialize(__file__)

# 回调函数 功能为收到更新后请求最新的report数据
def my_callback_func(data_str):
    print("Callback received data:", data_str)
    code_json = json.loads(data_str)
    print(f"codes = {code_json.get('Code')}")
    report_ptr = tq.get_market_snapshot(code_json.get('Code'))
    print(report_ptr)
    return None

sub_hq = tq.subscribe_hq(stock_list=['300170.SZ'
                                     ,'000001.SH','588200.SH', '300368.SZ', '300719.SZ', '300382.SZ', '000048.SZ'
                                     , '300251.SZ']
                         , callback=my_callback_func)
print(sub_hq)

# 收到更新时策略需要正在运行
while True:
	time.sleep(1)

