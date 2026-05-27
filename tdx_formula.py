from tqcenter import tq
from datetime import datetime
tq.initialize(__file__)

# test_md = tq.get_market_data(stock_list=['688318.SH'], count=10, period='1d')
# format_md = tq.formula_format_data(test_md)
# print(format_md)

# formula_set_k = tq.formula_set_data(stock_code='688318.SH', stock_period='1d', stock_data=format_md['688318.SH'], count=len(format_md['688318.SH']))
# print(formula_set_k)

# formula_set_res = tq.formula_set_data_info(stock_code='688318.SH',stock_period='1d', count=100,dividend_type=1)
# print(formula_set_res)

# #技术指标公式MACD
# formula_zb = tq.formula_zb(formula_name='MACD', formula_arg='12,26,9')
# print(formula_zb)
# #条件选股公式UPN
# formula_xg = tq.formula_xg(formula_name='UPN', formula_arg='3')
# print(formula_xg)
# #专家系统公式CCI
# formula_exp = tq.formula_zb(formula_name='CCI', formula_arg='12')
# print(formula_exp)

stock_list = tq.get_stock_list("5")
# print("stock_list: ", stock_list)
def calc_xg_format(stock_list):
    mul_xg_res = tq.formula_process_mul_xg(
        formula_name='21PP强突破',
        formula_arg='',
        return_count=1,
        return_date=True,
        stock_list=stock_list, #['601127.SH','600160.SH','600115.SH','000409.SZ','000510.SZ'],
        stock_period='1d',
        count=200,
        dividend_type=1)
    # print(mul_xg_res)
    ret = []
    for x in mul_xg_res:
        xv = mul_xg_res[x]
        if x == 'ErrorId':
            continue
        # print(xv)
        # print(mul_xg_res[x])
        for y in xv:
            yitem = (xv[y][-1])
        #     # print(yitem)
            if yitem['Value'] == '1':
                # print(x, y, yitem['Date'])
                ret.append(x)
    
    return ret
            
# calc_format()

def calc_xg():
    len1 = len(stock_list)
    loop = 100
    for i in range(0, len1, loop):
        ret = calc_xg_format(stock_list[i:i+loop])
        # print(ret)
        if ret == []:
            continue
        zxg_result = tq.send_user_block(block_code='CSBK4', stocks=ret)

create_ptr = tq.create_sector(block_code='CSBK4', block_name='测试板块4')

t = datetime.now()
print("start", t)
calc_xg()
print("end", datetime.now(), datetime.now() - t)
# formule_all = tq.formula_get_all(formula_type=0)
# print(formule_all)