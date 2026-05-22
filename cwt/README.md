# CWT - A股专业财务数据工具集

自动下载、更新A股专业财务数据并保存到 ClickHouse 数据库。

## 目录结构

```
user/cwt/
├── __init__.py       # 包入口
├── fields.py         # 字段定义（Fn001-Fn106 等）
├── database.py       # ClickHouse 数据库操作层
├── fetcher.py        # 通达信数据获取器
├── updater.py        # 自动更新器（支持全量/增量/定时）
└── main.py           # 命令行入口
```

## 快速开始

### 1. 初始化数据库

```bash
cd D:\soft\new_tdx_mock\PYPlugins\user
python -m cwt.main --init
```

### 2. 首次全量下载（全部A股，所有字段）

```bash
python -m cwt.main --full --fields all
```

### 3. 增量更新（默认，更新近90天数据）

```bash
python -m cwt.main
```

### 4. 更新单只股票

```bash
python -m cwt.main --stock 600519.SH --fields Fn001,Fn002,Fn007,Fn014
```

### 5. 查看状态

```bash
python -m cwt.main --status
```

### 6. 定时自动更新（每天 17:30）

```bash
python -m cwt.main --schedule 17:30
```

## 核心功能

### FinancialDataUpdater

```python
from cwt import FinancialDataUpdater

updater = FinancialDataUpdater()

# 全量更新
result = updater.full_update(
    include_bj=True,        # 包含北交所
    field_list=['Fn001', 'Fn002', 'Fn007', 'Fn014'],
    start_time='20200101',
    end_time='',
    report_type='announce_time',
)

# 增量更新（近90天）
result = updater.incremental_update(days_back=90)

# 一键更新所有类型
result = updater.update_all()

# 定时更新
updater.schedule_update(hour=17, minute=30, update_type='incremental')
```

### ClickHouseDB

```python
from cwt import ClickHouseDB

db = ClickHouseDB({
    'host': 'localhost',
    'port': 18123,
    'database': 'quantdb',
    'username': 'default',
    'password': '123456',
})

# 初始化所有表
db.init_all_tables()

# 查询数据
df = db.query("SELECT * FROM stock_financial_data WHERE stock_code = '600519.SH' LIMIT 10")

# 获取状态
status = db.get_all_status()
print(status)

db.close()
```

### FinancialDataFetcher

```python
from cwt import FinancialDataFetcher

fetcher = FinancialDataFetcher(batch_size=50)

# 获取所有A股代码
codes = fetcher.get_all_a_stock_codes()

# 获取专业财务数据
data = fetcher.get_financial_data(['600519.SH'], field_list=['Fn001', 'Fn014'])

# 获取基础财务数据（不需要下载专业财务数据）
base = fetcher.get_base_info(['600519.SH'])

# 获取除权除息数据
div = fetcher.get_dividend_data('600519.SH', start_time='20200101', end_time='20250601')
```

## 数据表

| 表名 | 说明 |
|------|------|
| `stock_financial_data` | 专业财务数据（Fn001-Fn106） |
| `stock_base_info` | 基础财务数据（J_zgb, J_fz 等） |
| `stock_dividend_data` | 除权除息数据（分红/送股/配股） |
| `stock_list` | 股票列表 |
| `update_log` | 更新日志 |

## 字段说明

| 字段 | 说明 |
|------|------|
| Fn001 | 每股收益(元) |
| Fn002 | 每股净资产(元) |
| Fn007 | 净利润(万元) |
| Fn009 | 主营收入(万元) |
| Fn011 | 利润总额(万元) |
| Fn014 | 净资产收益率(%) |
| Fn017 | 总资产(万元) |
| Fn022 | 负债总额(万元) |
| Fn025 | 负债比率(%) |
| Fn027 | 经营现金净流量(万元) |
| Fn032 | 股东权益(万元) |
| Fn041 | 流动比率 |
| Fn042 | 速动比率 |

完整字段列表见 `fields.py`。

## ClickHouse 配置

默认配置：
```python
{
    'host': 'localhost',
    'port': 18123,
    'database': 'quantdb',
    'username': 'default',
    'password': '123456',
}
```

可通过环境变量或配置文件覆盖。创建 `config.json`：
```json
{
    "host": "192.168.1.100",
    "port": 18123,
    "database": "quantdb",
    "username": "your_user",
    "password": "your_pass"
}
```

使用：`python main.py --config config.json`

## 注意事项

1. **确保通达信客户端已启动并登录**，数据获取依赖本地客户端
2. **专业财务数据需先在客户端下载**：功能 -> 数据下载 -> 专业财务数据
3. **首次全量更新耗时长**（4000+只股票），建议分批或夜间执行
4. **增量更新建议频率**：每天收市后一次（17:00-18:00最佳）
5. 客户端未启动会报错：`TPythClient` 初始化失败
