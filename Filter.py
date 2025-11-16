import sys
import tushare as ts
import pandas as pd
import time
import os
import json
from concurrent.futures import ThreadPoolExecutor
import concurrent.futures
from datetime import datetime
import AkData
import TushareData
import TradingRange
import RangeBox
import FinancialAnalyzer


# 配置参数
STOCK_LIST_FILE = 'stock_list.csv'
LAST_LIST = 'results_20250227211548.csv'
MAX_WORKERS = 5  # 根据API限制调整线程数
YEAR_RANGE = 2
WEEK_RANGE = 52
CALLS_PER_MINUTE = 120  # 每分钟最大调用次数

def get_or_update_stock_list():
    """获取/更新股票列表并保存到本地"""
    # 从文件加载已有数据
    if os.path.exists(STOCK_LIST_FILE):
        existing_df = pd.read_csv(STOCK_LIST_FILE, encoding='utf-8')
        #existing_df = pd.read_csv(LAST_LIST, encoding='utf-8')
    else:
        existing_df = pd.DataFrame(columns=['ts_code', 'name', 'market', 'list_date'])

    try:
        # 从API获取最新全量数据
        new_df = tsData.get_all_a_share_stocks()

        # 合并新旧数据：保留新增股票，剔除已退市股票
        merged_df = pd.concat([existing_df, new_df]).drop_duplicates(
            subset=['ts_code'], keep=False)
        merged_df = pd.concat([merged_df, new_df])

        # 保存更新后的列表
        merged_df.to_csv(STOCK_LIST_FILE, index=False, encoding='utf-8')
        return merged_df[['ts_code', 'name']].values.tolist()
    except Exception as e:
        print(f"Error fetching stock list: {str(e)}")
        return existing_df[['ts_code', 'name']].values.tolist()

def process_stock(ts_code, name, use_akshare=False):
    """处理单只股票的核心逻辑"""
    try:
        # 排除ST股
        if 'ST' in name:
            return None

        # 获取前复权数据
        start_date = (pd.Timestamp.now() - pd.DateOffset(weeks=WEEK_RANGE)).strftime('%Y%m%d')
        end_date = pd.Timestamp.now().strftime('%Y%m%d')
        
        if use_akshare:
            df = akData.get_stock_data_by_akshare(stock_code=ts_code, start_date=start_date, end_date=end_date)
            # 替换列名
            df.rename(columns={'收盘': 'Close', '最高': 'High', '最低': 'Low', '开盘': 'Open'}, inplace=True)
        else:
            try:
                df = tsData.get_stock_data_by_tushare(stock_code=ts_code, start_date=start_date, end_date=end_date)
                df.rename(columns={'close': 'Close', 'high': 'High', 'low': 'Low', 'open': 'Open'}, inplace=True)
            except Exception as e:
                print(f"Error fetching data from Tushare for {ts_code}: {str(e)[:50]}")
                df = akData.get_stock_data_by_akshare(stock_code=ts_code, start_date=start_date, end_date=end_date)
                # 替换列名
                df.rename(columns={'收盘': 'Close', '最高': 'High', '最低': 'Low', '开盘': 'Open'}, inplace=True)
                use_akshare = True
        
        if df is None or len(df) < 50:
            return None
        
        #return (ts_code, name) if RangeBox.is_weekly_box_pdf_a_share(df,104) else None
        if(RangeBox.is_weekly_box_pdf_a_share(df,104)):
            if use_akshare == True:
                analyzer = FinancialAnalyzer.FinancialAnalyzer(akData.get_balance_sheet(ts_code), akData.get_income_statement(ts_code), akData.get_cash_flow(ts_code), akData.get_current_stock_price(ts_code))
            else:
                analyzer = FinancialAnalyzer.FinancialAnalyzer(tsData.get_balance_sheet(ts_code), tsData.get_income_statement(ts_code), tsData.get_cash_flow(ts_code), tsData.get_current_stock_price(ts_code))
            return (ts_code, name) if analyzer.analyze_all() else None
        else:
            return None
    except Exception as e:
        print(f"process_stock() Error processing {ts_code}: {str(e)[:100]}")  # 截断错误信息
        return None

def load_config():
    """加载配置文件"""
    with open('config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    return config

if __name__ == '__main__':
    # 设置控制台编码为UTF-8
    sys.stdout.reconfigure(encoding='utf-8')

    tsData = TushareData.TushareData(api_token='1d307b43feb5ad01c6055735547fd5a181684662125fbdb9c07f71fe')
    akData = AkData.AkShareData()

    # 加载配置文件
    config = load_config()
    stock_list = config.get('stock_list', [])
    start_index = config.get('start_index', 1)
    end_index = config.get('end_index', 8732)

    # 如果配置文件中没有指定股票列表，则更新股票列表
    if not stock_list:
        stock_list = get_or_update_stock_list()
    
    # 根据配置文件中的索引范围选择股票
    stock_list = stock_list[start_index:end_index]
    
    print(f"待处理股票总数: {len(stock_list)}")
    
    # 步骤2: 多线程处理
    results = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_to_code = {executor.submit(process_stock, code, name): (code, name) for code, name in stock_list}
        
        for future in concurrent.futures.as_completed(future_to_code):
            res = future.result()
            if res:
                results.append(res)
            # 添加延迟以保证每分钟调用不超过120次
            time.sleep(60 / CALLS_PER_MINUTE)
    
    # 输出结果
    print(f"\n符合条件的股票({len(results)}只):")
    for code, name in results:
        print(f"{code} - {name}")
    
    # 保存结果到以日期命名的文件中
    result_df = pd.DataFrame(results, columns=['ts_code', 'name'])
    date_str = datetime.now().strftime('%Y%m%d%H%M%S')
    result_file = f'results_{date_str}.csv'
    result_df.to_csv(result_file, index=False, encoding='utf-8')
    print(f"结果已保存到文件: {result_file}")