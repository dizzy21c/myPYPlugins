import argparse
from tqcenter import tq
import time
from myqamongo import MongoIo
from datetime import datetime as datetime, time as dttime
from pypinyin import pinyin, lazy_pinyin, Style

def chinese_to_pinyin(text: str, style: Style = Style.NORMAL, separator: str = "") -> str:
    """
    汉字转拼音
    :param text: 中文字符串
    :param style: 拼音格式
        Style.NORMAL: 无声调（默认）
        Style.TONE: 带声调
        Style.TONE2: 数字声调
        Style.FIRST_LETTER: 只返回首字母
    :param separator: 拼音分隔符
    :return: 拼接后的拼音字符串
    """
    # lazy_pinyin 自动处理多音字，返回拼音列表
    pinyin_list = lazy_pinyin(text, style=style)
    return separator.join(pinyin_list)

'''
    利用此示例需要先在客户端下载全A股盘后数据，不然结果不准确

'''

def do_day_select(outKey, code, out_t, ins_func, date_stamp, price, time):
    return {'_id':outKey
            , 'code': code
            # , 'name':"%s-%s"%(code, codeName(codeNameDf, code))
            , 'name':"%s-%s"%(code, code)
            , 'date': out_t
            , 'price': price
            , 'time': time
            # , 'open': tOpen
            # , 'high':high
            # , 'low': low
            # , 'nClose': nClose
            # , 'nOpen': nOpen
            # , 'noPct': noPct
            # , 'n2oPct': n2oPct
            # , 'n2cPct': n2cPct
            , 'func': ins_func
            , 'score':1
            , 'date_stamp':date_stamp
            }

def save_calc_result(all_calc_data, key, tblFlg, mongo_mp):
    # return
    ins_datas = []
    tblName = 'day-select-%s' % tblFlg
    if len(all_calc_data) > 0:
        # for x in all_calc_data:
#                 if all_calc_data[x]['score'] > 1: ###### for test one
            # ins_datas.append(all_calc_data[x])
            
#             print("today", today, len(ins_datas))
        if len(all_calc_data) > 0:
            try:
                mongo_mp.save(tblName, all_calc_data)
            except Exception as e:
#                     print("ins mongo batch data error, code:", code)
                for sing_data in ins_datas:
                    try:
                        mongo_mp.save(tblName, sing_data)
                    except Exception as e2:
                        # if code == '000002':
                        # print("ins mongo sing data error, code:", tblName, sing_data['_id'])
                        mongo_mp.remove(tblName, sing_data['_id'])
                        mongo_mp.save(tblName, sing_data)
    # print("do_day_select-end", key, len(all_calc_data))


def calc_func(mongodb, codes, function_name, start_time, end_time, count=0):
    print("正在处理 {}，请等待...".format( function_name))
    start = time.time()

    out_t = f'{end_time[:4]}-{end_time[4:6]}-{end_time[6:8]}'
    date_stamp = time.mktime(time.strptime(out_t, '%Y-%m-%d'))
    # print("date_stamp", function_name, date_stamp, out_t)

    # print("kaishi：", time.time())
    upn_stocks = []
    mul_xg_result = tq.formula_process_mul_xg(
        formula_name=function_name,
        formula_arg='',
        return_count=1,
        return_date=False,
        stock_list=codes,
        stock_period='1d',
        start_time=start_time,
        end_time=end_time,
        count=count,
        dividend_type=1)
    # print(mul_xg_result)

    # ret = []
    # for x in mul_xg_result:
    #     xv = mul_xg_result[x]
    #     if x == 'ErrorId':
    #         continue
    #     for y in xv:
    #         yitem = (xv[y][-1])
    #         if yitem['Value'] == '1':
    #             upn_stocks.append(x)

    pfunc_name = chinese_to_pinyin(function_name, Style.FIRST_LETTER, separator='')

    if mul_xg_result:
        for key in mul_xg_result:
            if key != "ErrorId":
                xv = mul_xg_result[key]
                # print("xv", xv)
                for y in xv:
                    chkV = (xv[y][-1])
                    if chkV is not None and chkV == '1':
                        outKey = "%s-%s-%s" % (key, out_t, pfunc_name)
                        nkey = do_day_select(outKey, key, out_t, pfunc_name, date_stamp,1, 1)
                        upn_stocks.append(nkey)
                        # break
                    # if yitem['Value'] == '1':
                # if xv and xv[-1]['Value'] == '1':
                    # upn_stocks.append(key)
                # break
    #             if mul_xg_result[key]['UP3'] and mul_xg_result[key]['UP3'][-1] == '1':
    #                 upn_stocks.append(key)


    # print("符合{}公式选股条件的股票列表：{}", function_name, len(upn_stocks)) #, upn_stocks)
    print("Fun {} calc nums: {}, time: {} 秒".format(function_name, len(upn_stocks), time.time() - start))

    save_calc_result(upn_stocks, key, 'tblFlg2', mongodb)

    # print("符合UPN公式选股条件的股票数量：", len(upn_stocks))

if __name__ == '__main__':
    allstart = time.time()
    parser = argparse.ArgumentParser(description='TDX 公式选股')

    parser.add_argument('--function_name', '-f', type=str, required=True, help='TDX 公式名')
    parser.add_argument('--start_time', '-s', type=str, required=True, help='起始时间, 格式 YYYYMMDD')
    parser.add_argument('--end_time', '-e', type=str, required=True, help='结束时间, 格式 YYYYMMDD')
    args = parser.parse_args()

    function_name = args.function_name
    start_time = args.start_time
    end_time = args.end_time

    mongo_mp = MongoIo()

    tq.initialize(__file__)
    if function_name == 'all':
        formule_all = tq.formula_get_all(formula_type=1)
    else:
        formule_all = [{'acCode':function_name, 'isSys': 0}]
    

    #先获取A股全部股票
    all_stocks = tq.get_stock_list(market='5')
    for func_name in formule_all:
        if func_name['isSys'] == 1:
            continue
        function_name = func_name['acCode']
        try:
            calc_func(mongo_mp, all_stocks, function_name, start_time, end_time)
        except Exception as e:
            print("calc_func error", function_name, e)
            # break
        # break
        
    print("all time: {} 秒".format(time.time() - allstart))
    # zxg_result = tq.send_user_block(block_code='CS1', stocks=upn_stocks)
