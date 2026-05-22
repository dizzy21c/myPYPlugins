"""
字段定义 - 通达信专业财务数据字段代码及说明
"""

# ============================================================
# 专业财务数据字段 (FnXXX) - 用于 get_financial_data
# 需要先在客户端下载专业财务数据
# ============================================================

# ---------- 财报日期字段 ----------
FINANCIAL_REPORT_DATE = [
    'Fn193',  # 报表日期
    'Fn194',  # 公告日期
]

# ---------- 每股指标 ----------
PER_SHARE_INDICATORS = [
    'Fn001',  # 每股收益(元)
    'Fn002',  # 每股净资产(元)
    'Fn003',  # 每股公积金(元)
    'Fn004',  # 每股未分配利润(元)
    'Fn005',  # 总股本(万股)
    'Fn006',  # 流通股本(万股)
]

# ---------- 利润相关 ----------
PROFIT_INDICATORS = [
    'Fn007',  # 净利润(万元)
    'Fn008',  # 净利润同比增减(%)
    'Fn009',  # 主营收入(万元)
    'Fn010',  # 主营利润(万元)
    'Fn011',  # 利润总额(万元)
    'Fn012',  # 税后利润(万元)
    'Fn013',  # 主营业务利润率(%)
    'Fn014',  # 净资产收益率(%)
    'Fn015',  # 销售毛利率(%)
    'Fn016',  # 主营收入同比增减(%)
]

# ---------- 资产与负债 ----------
BALANCE_INDICATORS = [
    'Fn017',  # 总资产(万元)
    'Fn018',  # 流动资产(万元)
    'Fn019',  # 固定资产(万元)
    'Fn020',  # 无形资产(万元)
    'Fn021',  # 长期投资(万元)
    'Fn022',  # 负债总额(万元)
    'Fn023',  # 流动负债(万元)
    'Fn024',  # 长期负债(万元)
    'Fn025',  # 负债比率(%)
    'Fn026',  # 资本公积金(万元)
]

# ---------- 现金流量 ----------
CASHFLOW_INDICATORS = [
    'Fn027',  # 经营现金净流量(万元)
    'Fn028',  # 投资现金净流量(万元)
    'Fn029',  # 筹资现金净流量(万元)
    'Fn030',  # 现金净流量(万元)
    'Fn031',  # 经营现金净流量增长率(%)
]

# ---------- 股东权益 ----------
EQUITY_INDICATORS = [
    'Fn032',  # 股东权益(万元)
    'Fn033',  # 主营业务收入(万元)
    'Fn034',  # 利息支出(万元)
    'Fn035',  # 营业成本(万元)
    'Fn036',  # 投资收益(万元)
    'Fn037',  # 营业外收支(万元)
    'Fn038',  # 税前利润(万元)
    'Fn039',  # 所得税(万元)
    'Fn040',  # 少数股东权益(万元)
]

# ---------- 偿债能力 ----------
SOLVENCY_INDICATORS = [
    'Fn041',  # 流动比率
    'Fn042',  # 速动比率
    'Fn043',  # 应收帐款周转天数
    'Fn044',  # 存货周转天数
    'Fn045',  # 存货周转率
    'Fn046',  # 应收帐款周转率
]

# ---------- 营运能力 ----------
OPERATION_INDICATORS = [
    'Fn047',  # 资产周转率
    'Fn048',  # 固定资产周转率
    'Fn049',  # 总资产周转率
    'Fn050',  # 股东权益周转率
]

# ---------- 成长能力 ----------
GROWTH_INDICATORS = [
    'Fn051',  # 主营利润增长率
    'Fn052',  # 税后利润增长率
    'Fn053',  # 固定资产原值增长率
    'Fn054',  # 股东权益增长率
    'Fn055',  # 总资产增长率
]

# ---------- 其他 ----------
OTHER_INDICATORS = [
    'Fn056',  # 主营利润比重
    'Fn057',  # 经营现金占利润比例
    'Fn058',  # 经营现金占流动负债比例
    'Fn059',  # 经营现金净流量占流入比例
    'Fn060',  # 经营现金净流量占流出比例
    'Fn061',  # 流动负债比率
    'Fn062',  # 固定资产比率
    'Fn063',  # 长期负债比率
    'Fn064',  # 股东权益比率
    'Fn065',  # 流动资产比率
    'Fn066',  # 总资产报酬率
    'Fn067',  # 主营收入增长率
]

# ---------- 高频指标 ----------
HIGH_FREQ_INDICATORS = [
    'Fn100',  # 每股现金流(元)
    'Fn101',  # 每股经营现金流(元)
    'Fn102',  # 每股资本公积金(元)
    'Fn103',  # 每股未分配利润(元)
    'Fn104',  # 每股净资产增长率(%)
    'Fn105',  # 基本每股收益(元)
    'Fn106',  # 稀释每股收益(元)
]

# ---------- 完整字段列表 ----------
ALL_FINANCIAL_FIELDS = (
    FINANCIAL_REPORT_DATE
    + PER_SHARE_INDICATORS
    + PROFIT_INDICATORS
    + BALANCE_INDICATORS
    + CASHFLOW_INDICATORS
    + EQUITY_INDICATORS
    + SOLVENCY_INDICATORS
    + OPERATION_INDICATORS
    + GROWTH_INDICATORS
    + OTHER_INDICATORS
    + HIGH_FREQ_INDICATORS
)

# 常用字段（推荐默认使用）
COMMON_FINANCIAL_FIELDS = [
    'Fn193',  # 报表日期
    'Fn001',  # 每股收益
    'Fn002',  # 每股净资产
    'Fn007',  # 净利润
    'Fn009',  # 主营收入
    'Fn011',  # 利润总额
    'Fn014',  # 净资产收益率
    'Fn017',  # 总资产
    'Fn022',  # 负债总额
    'Fn025',  # 负债比率
    'Fn032',  # 股东权益
]


# ============================================================
# 基础财务数据字段 - 用于 get_stock_info
# 不需要下载专业财务数据
# ============================================================
BASE_STOCK_FIELDS = [
    'J_zgb',      # 总股本
    'J_ltag',     # 流通A股
    'J_zgb5y',    # 总股本(5年)
    'J_zczb',     # 资产总额
    'J_ldzc',     # 流动资产
    'J_gdzc',     # 固定资产
    'J_wxzc',     # 无形资产
    'J_cqtz',     # 长期投资
    'J_fz',       # 负债总额
    'J_ldfz',     # 流动负债
    'J_cqfz',     # 长期负债
    'J_zbgjj',    # 资本公积金
    'J_wfp',      # 未分配利润
    'J_yyly',     # 主营业务利润
    'J_yysr',     # 主营业务收入
    'J_jlr',      # 净利润
    'J_lrze',     # 利润总额
    'ActiveCapital',  # 流通股本
    'TotalEquity',    # 股东权益
    'ActiveCapital',  # 流通股本
]

# ============================================================
# 股票交易数据字段 (GPXXX) - 用于 get_gpjy_value
# ============================================================
GPJY_FIELDS = [
    'GP1',   # 开盘价
    'GP2',   # 最高价
    'GP3',   # 最低价
    'GP4',   # 收盘价
    'GP5',   # 成交量
    'GP6',   # 成交额
    'GP7',   # 涨跌
    'GP8',   # 涨跌幅
    'GP9',   # 振幅
    'GP10',  # 换手率
]

# ============================================================
# 除权除息数据字段 - 用于 get_divid_factors
# ============================================================
DIVID_FIELDS = [
    'Date',         # 日期
    'Type',         # 类型(分红/送股/配股/增发)
    '送你',         # 送股数
    '配股',         # 配股数
    '配股价',       # 配股价格
    '红利',         # 分红金额
    '增发',         # 增发数量
    '首发',         # 首发
    '股权激励',     # 股权激励
]


# ============================================================
# 字段名称映射 (用于ClickHouse建表)
# ============================================================
FIELD_NAME_MAP = {
    # 财报日期
    'Fn193': 'report_date',
    'Fn194': 'announce_date',
    # 每股指标
    'Fn001': 'eps',
    'Fn002': 'net_asset_per_share',
    'Fn003': 'capital_reserve_per_share',
    'Fn004': 'undistributed_profit_per_share',
    'Fn005': 'total_shares',
    'Fn006': 'float_shares',
    # 利润
    'Fn007': 'net_profit',
    'Fn008': 'net_profit_growth',
    'Fn009': 'main_revenue',
    'Fn010': 'main_profit',
    'Fn011': 'total_profit',
    'Fn012': 'after_tax_profit',
    'Fn013': 'main_profit_margin',
    'Fn014': 'roe',
    'Fn015': 'gross_margin',
    'Fn016': 'revenue_growth',
    # 资产负债
    'Fn017': 'total_assets',
    'Fn018': 'current_assets',
    'Fn019': 'fixed_assets',
    'Fn020': 'intangible_assets',
    'Fn021': 'long_term_invest',
    'Fn022': 'total_liabilities',
    'Fn023': 'current_liabilities',
    'Fn024': 'long_term_liabilities',
    'Fn025': 'debt_ratio',
    'Fn026': 'capital_reserve',
    # 现金流
    'Fn027': 'operating_cash_flow',
    'Fn028': 'investing_cash_flow',
    'Fn029': 'financing_cash_flow',
    'Fn030': 'net_cash_flow',
    'Fn031': 'cash_flow_growth',
    # 股东权益
    'Fn032': 'shareholder_equity',
    'Fn033': 'main_business_revenue',
    'Fn034': 'interest_expense',
    'Fn035': 'operating_cost',
    'Fn036': 'investment_income',
    'Fn037': 'non_operating_income',
    'Fn038': 'pre_tax_profit',
    'Fn039': 'income_tax',
    'Fn040': 'minority_interest',
    # 偿债/营运
    'Fn041': 'current_ratio',
    'Fn042': 'quick_ratio',
    'Fn043': 'receivable_turnover_days',
    'Fn044': 'inventory_turnover_days',
    'Fn045': 'inventory_turnover',
    'Fn046': 'receivable_turnover',
    'Fn047': 'asset_turnover',
    'Fn048': 'fixed_asset_turnover',
    'Fn049': 'total_asset_turnover',
    'Fn050': 'equity_turnover',
    # 成长
    'Fn051': 'main_profit_growth_rate',
    'Fn052': 'after_tax_profit_growth_rate',
    'Fn053': 'fixed_asset_growth_rate',
    'Fn054': 'equity_growth_rate',
    'Fn055': 'asset_growth_rate',
    # 其他
    'Fn056': 'main_profit_ratio',
    'Fn057': 'cash_to_profit_ratio',
    'Fn058': 'cash_to_current_liab_ratio',
    'Fn059': 'cash_to_inflow_ratio',
    'Fn060': 'cash_to_outflow_ratio',
    'Fn061': 'current_liab_ratio',
    'Fn062': 'fixed_asset_ratio',
    'Fn063': 'long_term_liab_ratio',
    'Fn064': 'equity_ratio',
    'Fn065': 'current_asset_ratio',
    'Fn066': 'total_asset_return',
    'Fn067': 'revenue_growth_rate',
    # 高频
    'Fn100': 'cash_per_share',
    'Fn101': 'operating_cash_per_share',
    'Fn102': 'reserve_per_share',
    'Fn103': 'undistributed_ps',
    'Fn104': 'naps_growth_rate',
    'Fn105': 'basic_eps',
    'Fn106': 'diluted_eps',
    # 基础财务
    'J_zgb': 'total_share_capital',
    'J_ltag': 'float_a_share',
    'J_zczb': 'total_assets_j',
    'J_ldzc': 'current_assets_j',
    'J_gdzc': 'fixed_assets_j',
    'J_wxzc': 'intangible_assets_j',
    'J_cqtz': 'long_term_invest_j',
    'J_fz': 'total_liabilities_j',
    'J_ldfz': 'current_liabilities_j',
    'J_cqfz': 'long_term_liabilities_j',
    'J_zbgjj': 'capital_reserve_j',
    'J_wfp': 'undistributed_profit_j',
    'J_yyly': 'main_profit_j',
    'J_yysr': 'main_revenue_j',
    'J_jlr': 'net_profit_j',
    'J_lrze': 'total_profit_j',
    'ActiveCapital': 'active_capital',
    'TotalEquity': 'total_equity',
}


def get_field_name(fn_code: str) -> str:
    """将字段代码转为英文字段名"""
    return FIELD_NAME_MAP.get(fn_code, fn_code.lower())


def get_fn_fields(prefix: str = '') -> list:
    """获取指定类别的字段列表"""
    mapping = {
        'report': FINANCIAL_REPORT_DATE,
        'per_share': PER_SHARE_INDICATORS,
        'profit': PROFIT_INDICATORS,
        'balance': BALANCE_INDICATORS,
        'cashflow': CASHFLOW_INDICATORS,
        'equity': EQUITY_INDICATORS,
        'solvency': SOLVENCY_INDICATORS,
        'operation': OPERATION_INDICATORS,
        'growth': GROWTH_INDICATORS,
        'high_freq': HIGH_FREQ_INDICATORS,
        'common': COMMON_FINANCIAL_FIELDS,
        'all': ALL_FINANCIAL_FIELDS,
    }
    fields = mapping.get(prefix.lower(), COMMON_FINANCIAL_FIELDS)
    return [f for f in fields if f]
