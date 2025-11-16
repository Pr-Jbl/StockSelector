import numpy as np

def is_trading_range(df):
    """判断股票是否在箱体震荡，输入为DataFrame，输出为True或False"""
    try:
        if df is None or df.empty:
            raise ValueError("输入的DataFrame为空或无效。")
        
        # 获取收盘价
        prices = df['Close'].values
        
        # 排除极端值（5%~95%分位）
        lower_bound = np.percentile(prices, 5)
        upper_bound = np.percentile(prices, 95)
        filtered_prices = prices[(prices >= lower_bound) & (prices <= upper_bound)]
        
        # 计算价格在箱体内的比例
        in_box_ratio = len(filtered_prices) / len(prices)
        
        # 判断是否在箱体震荡
        return in_box_ratio >= 0.9

    except Exception as e:
        print(f"Error determining trading range: {str(e)[:50]}")
        return False
