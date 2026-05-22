from tqcenter import tq
import pandas as pd

tq.initialize(__file__)

# 1. 拉取所需底层字段
fields = [
    'FN197', 'FN199', 'FN175', 'FN167',  # 杜邦分析
    'FN107', 'FN134', 'FN228', 'FN220',  # 盈利质量
    'FN183', 'FN191', 'FN35', 'FN72'     # 成长与风险
]

data = tq.get_financial_data(
    stock_list=['600519.SH'],  # 示例：海康威视
    field_list=fields,
    start_time='20200101',
    report_type='announce_time'
)

df = data['600519.SH'].copy()
# print("啊", df.head())
# print("啊-1", type(df['FN35']))
# print("啊-1", type(df['FN72']))
# 2. 计算自定义衍生指标
df['商誉风险比(%)'] = (df['FN35'].str.strip().astype(float) / df['FN72'].str.strip().astype(float)) * 100
# 盈利质量评分：经营现金流/净利润，并打标签
df['现金利润比'] = df['FN228'].str.strip().astype(float)  # 已给出
df['现金质量评价'] = df['现金利润比'].apply(lambda x: '优秀' if x > 1.2 else ('一般' if x > 0.8 else '警惕'))

# 3. 设置为按报告期排序
df = df.sort_values('tag_time')

# 4. 打印关键分析列
print(df[['tag_time', 'FN197', 'FN199', 'FN175', 'FN167',
          '现金利润比', '现金质量评价', '商誉风险比(%)', 'FN183', 'FN191']].to_string())