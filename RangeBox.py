import pandas as pd
import numpy as np
import talib
from scipy.stats import gaussian_kde

def dynamic_volatility(close_prices, annualize=True):
    """计算对数收益率波动率（可年化）"""
    log_returns = np.log(close_prices).diff().dropna()
    weekly_volatility = log_returns.std()
    if annualize:
        return weekly_volatility * np.sqrt(52)  # 年化波动率
    return weekly_volatility

def dynamic_iqr_multiplier(volatility):
    """A股波动率自适应IQR乘数"""
    if volatility < 0.25:    # 低波动（如震荡市）
        return 1.5
    elif volatility < 0.4:    # 中波动（常态市场）
        return 1.8
    else:                     # 高波动（政策/事件驱动）
        return 2.2

def dynamic_density_threshold(volatility):
    """A股动态概率阈值调整"""
    if volatility < 0.25:
        return 0.80   # 低波动时严格阈值
    elif volatility < 0.4:
        return 0.75   # 常态市场基准
    else:
        return 0.70   # 高波动放宽条件

def is_weekly_box_pdf_a_share(data, window=52, adx_threshold=18, fuzzy_factor=0.2):
    """
    A股定制版PDF箱体判断（集成动态参数）
    :param fuzzy_factor: 允许突破箱体的周数比例
    """
    # 标准化列名
    #data.rename(columns={'收盘': 'Close', '最高': 'High', '最低': 'Low', '开盘': 'Open'}, inplace=True)
    # 数据校验
    required_cols = {'Open', 'High', 'Low', 'Close'}
    if not required_cols.issubset(data.columns):
        raise ValueError("数据需包含Open、High、Low、Close列")
    
    close = data['Close'].iloc[-window:]
    if len(close) < 10:  # 至少10周数据
        return False

    # 计算动态波动率
    volatility = dynamic_volatility(close, annualize=True)
    price_range_ratio = (close.max() - close.min()) / close.mean()
    if price_range_ratio > 0.5:  # 波动幅度超15%则无效
        return False
    
    # 动态参数调整
    iqr_multiplier = dynamic_iqr_multiplier(volatility)
    density_threshold = dynamic_density_threshold(volatility)
    
    # 趋势过滤（ADX）
    data['ADX'] = talib.ADX(data['High'], data['Low'], data['Close'], timeperiod=26)
    current_adx = data['ADX'].iloc[-1]
    if current_adx > adx_threshold:
        return False

    # 核密度估计
    kde = gaussian_kde(close)
    x = np.linspace(close.min(), close.max(), 1000)
    pdf = kde(x)

    # 动态IQR箱体
    q1 = close.quantile(0.25)
    q3 = close.quantile(0.75)
    iqr = q3 - q1
    box_lower = q1 - iqr_multiplier * iqr
    box_upper = q3 + iqr_multiplier * iqr

    # 概率积分计算
    mask = (x >= box_lower) & (x <= box_upper)
    probability = np.trapezoid(pdf[mask], x[mask])

    # 模糊容忍判断
    in_box = (close >= box_lower) & (close <= box_upper)
    valid_weeks = in_box.sum()
    
    return (probability >= density_threshold) and (valid_weeks >= (1 - fuzzy_factor) * window)

# 使用示例 (A股默认参数)
# weekly_data = load_a_share_weekly_data()  
# result = is_weekly_box_pdf_a_share(weekly_data)
# print(f"A股周线箱体状态：{result}")