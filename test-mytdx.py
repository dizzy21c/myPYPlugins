## 读取工具包
from myqatdx.reader import TdxDailyBarReader, TdxLCMinBarReader
from myqatdx import MA, CROSS, EMA
## 初始化tdx的vipdoc目录
vippath = f'D:\\soft\\new_tdx\\vipdoc\\'

## 初始化读取日线数据工具。读取结果为pandas的DataFrame格式
daily = TdxDailyBarReader(vippath)

### 读取指定股票的全部日线数据。读取结果为pandas的DataFrame格式
dfd0 = daily.get_df('000001')
print(dfd0.head())

### 读取指定股票的日线数据(跳过前100条)
dfd1 = daily.get_df('000001', skip=100)
print(dfd1.head())

### 读取指定股票的日线数据(只读取最后100条)
dfd2 = daily.get_df('000001', skip=-100)
print(dfd2.head())



## 初始化读取5分钟数据工具
min5 = TdxLCMinBarReader(vippath)
### 读取指定股票的全部5分钟数据。读取结果为pandas的DataFrame格式
dfm50 = min5.get_df('000001')
print(dfm50.head())

### 读取指定股票的5分钟数据(跳过前100条)
dfm51 = min5.get_df('000001', skip=100)
print(dfm51.head())

### 读取指定股票的5分钟数据(只读取最后100条)
dfm52 = daily.get_df('000001', skip=-100)
print(dfm52.head())

## 初始化读取1分钟数据工具
min1 = TdxLCMinBarReader(vippath, 1)
### 读取指定股票的全部1分钟数据。读取结果为pandas的DataFrame格式
dfm10 = min5.get_df('000001')
print(dfm10.head())

### 读取指定股票的1分钟数据(跳过前100条)
dfm11 = min5.get_df('000001', skip=100)
print(dfm11.head())

### 读取指定股票的1分钟数据(只读取最后100条)
dfm12 = daily.get_df('000001', skip=-100)
print(dfm12.head())


## 支持的指标 均线指标，金叉死叉，指数移动平均线
from myqatdx import MA, CROSS, EMA, HHV, LLV, REF, BARSLAST, SUMS, SUMBARS, ABS, COUNT, FILTER
from myqatdx import MACD, KDJ, CCI, BBIBOLL, BBI
#, IF, AND, OR, NOT, SMA, STD, SUM, COUNT, MAX, MIN, OPEN, HIGH, LOW, CLOSE, VOLUME

### 计算均线
dfm10['ma5'] = MA(dfm10.close, 5)
dfm10['ma10'] = MA(dfm10.close, 10)

### 计算金叉死叉
dfm10['cross'] = CROSS(dfm10.ma5, dfm10.ma10)

### 计算指数移动平均线
dfm10['ema5'] = EMA(dfm10.close, 5)
dfm10['ema10'] = EMA(dfm10.close, 10)

### 计算金叉死叉
dfm10['crosse'] = CROSS(dfm10.ema5, dfm10.ema10)
dfm10['crosse'] = CROSS(dfm10.ema10, dfm10.ema5)

### 计算最高
dfm10['hhv'] = HHV(dfm10.close, 5)

### 计算最低
dfm10['llv'] = LLV(dfm10.close, 5)

### 计算前值
dfm10['ref'] = REF(dfm10.close, 1)

### 计算最近几次的值
dfm10['barlast'] = BARSLAST(dfm10.cross)

### 计算最近几次的值
dfm10['sum'] = SUMS(dfm10.close, 5)

### 计算最近几次的值
dfm10['sumbars'] = SUMBARS(dfm10.close, 5)

### 计算绝对值
dfm10['abs'] = ABS(dfm10.close)

### 计算计数
dfm10['count'] = COUNT(dfm10.close, 5)

### 计算过滤
dfm10['filter'] = FILTER(dfm10.close, 5)


