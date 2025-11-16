import yfinance as yf

def get_weekly_stock_data_by_yfinance(stock_code, start_date, end_date):
    """获取某只股票历史的周线数据并绘制K线图"""
    try:
        # 下载周线数据
        df_weekly = yf.download(stock_code, start=start_date, end=end_date, interval='1wk')

        # 检查数据是否获取成功
        if df_weekly.empty:
            raise ValueError("未能获取到股票数据，请检查股票代码和日期范围。")
        
        return df_weekly

    except Exception as e:
        print(f"Error fetching data for {stock_code}: {str(e)[:50]}")
        return None
