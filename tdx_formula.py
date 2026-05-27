from concurrent.futures import ProcessPoolExecutor, as_completed
from tqcenter import tq
from datetime import datetime
tq.initialize(__file__)

def calc_xg_format(tq, stock_list):
    """对给定股票列表执行公式计算，返回满足条件的股票代码列表"""
    mul_xg_res = tq.formula_process_mul_xg(
        formula_name='21PP强突破',
        formula_arg='',
        return_count=1,
        return_date=True,
        stock_list=stock_list,
        stock_period='1d',
        count=200,
        dividend_type=1)
    ret = []
    for x in mul_xg_res:
        xv = mul_xg_res[x]
        if x == 'ErrorId':
            continue
        for y in xv:
            yitem = (xv[y][-1])
            if yitem['Value'] == '1':
                ret.append(x)
    return ret

def init_tq_in_worker():
    """子进程初始化时重新初始化 tq 对象（C扩展不可跨进程传递）"""
    # import tqcenter
    # tqcenter.tq.initialize(__file__)
    # global tq
    # tq = tqcenter.tq
    pass

def calc_xg(tq):
    """多进程并行执行选股计算，汇总后统一发送板块"""
    stock_list = tq.get_stock_list("5")
    len1 = len(stock_list)
    loop = 400
    batch_size = 8  # 进程池大小

    # 分批：每批100只股票
    batches = [stock_list[i:i+loop] for i in range(0, len1, loop)]

    all_results = []

    # 使用进程池并行执行各批次
    with ProcessPoolExecutor(
        max_workers=min(batch_size, len(batches)),
        initializer=init_tq_in_worker
    ) as executor:
        futures = {executor.submit(calc_xg_format, tq, batch): batch for batch in batches}
        for future in as_completed(futures):
            batch = futures[future]
            try:
                ret = future.result()
                if ret:
                    all_results.extend(ret)
                    print(f"batch {batch[0]}~{batch[-1]}: {len(ret)} results")
            except Exception as e:
                print(f"batch {batch[0]}~{batch[-1]} error: {e}")

    # 合并去重后一次性发送板块
    if all_results:
        unique_results = list(set(all_results))
        zxg_result = tq.send_user_block(block_code='CSBK4', stocks=unique_results)
        print(f"total {len(unique_results)} unique stocks sent to block")

if __name__ == '__main__':
    create_ptr = tq.create_sector(block_code='CSBK4', block_name='测试板块4')

    t = datetime.now()
    print("start", t)
    calc_xg(tq)
    print("end", datetime.now(), datetime.now() - t)
# formule_all = tq.formula_get_all(formula_type=0)
# print(formule_all)