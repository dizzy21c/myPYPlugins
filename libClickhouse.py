
import clickhouse_connect

class ClickHouseClient:
    # stock_info_table = 'stock_info'
    
    def get_schema_code_list(self, stock_info_table):
        stock_info_table_schema = f'''
            CREATE TABLE IF NOT EXISTS {stock_info_table} (
                code String,
                market String,
                name String,
                listing_date UInt32,
                tdx_dycode String,						
                tdx_dyname String,
                rs_hycode_sim String,
                rs_hyname String,
                blockzscode String,
                underly_setcode String,
                underly_code String
            ) ENGINE = MergeTree()
            ORDER BY code
            '''
        return stock_info_table_schema

    def get_schema_divid_factors(self, table_name):
        schema = f'''
            CREATE TABLE IF NOT EXISTS {table_name} (
                code String,
                ex_div_date Date,
                Bonus Float64,
                ShareBonus Float64,
                Allotment Float64,
                AllotPrice Float64,
                Type String
            ) ENGINE = MergeTree()
            ORDER BY (code, ex_div_date)
            '''
        return schema

    def get_schema_gb_info(self, table_name):
        schema = f'''
            CREATE TABLE IF NOT EXISTS {table_name} (
                code String,
                gb_date Date,
                Zgb Float64,
                Ltgb Float64
            ) ENGINE = MergeTree()
            ORDER BY (code, gb_date)
            '''
        return schema
    
    def __init__(self, host='localhost', port = 8123, user='stock_user', password='stock_pass', database='stock_db'):
        # ===================== 1. 连接 ClickHouse =====================
        self.client = clickhouse_connect.get_client(
            host=host,       # 你的CH地址
            port=port,              # 默认端口
            user=user,         # 用户名
            password=password,            # 密码（没有就空）'stock_pass',            # 密码（没有就空）
            database=database      # 数据库名
        )
        
    def get_data(self, sql):
        return self.client.query(sql).result_rows

    def get_last_ex_div_date(self, table_name, code):
        """查询某只股票已保存的最新除权日期，返回字符串或空字符串"""
        result = self.client.query(f"SELECT max(ex_div_date) FROM {table_name} WHERE code = '{code}'")
        rows = result.result_rows
        if rows and rows[0][0]:
            if hasattr(rows[0][0], 'strftime'):
                return rows[0][0].strftime('%Y-%m-%d')
            return str(rows[0][0])
        return ''
    
    def new_table(self, table_name, createSql, drop = True):
        if drop:
            self.client.command(f'''
            DROP TABLE IF EXISTS {table_name}
            ''')

        # 自动创建表（根据 df 字段）
        self.client.command(createSql)
        
    def insert_data(self, table_name, df):
        self.client.insert_df(table_name, df)
