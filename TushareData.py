import tushare as ts
import pandas as pd

class TushareData:
    def __init__(self, api_token):
        ts.set_token(token=api_token)
        self.pro = ts.pro_api()

    def get_stock_data_by_tushare(self, stock_code, start_date, end_date):
        try:
            df = ts.pro_bar(
                ts_code=stock_code, 
                adj='qfq', 
                start_date=start_date,
                end_date=end_date,
                freq='W'
            )
            if df is None or df.empty:
                raise ValueError("未能获取到股票数据，请检查股票代码和日期范围。")
            return df
        except Exception as e:
            print(f"Error fetching data for {stock_code}: {str(e)[:100]}")
            return None

    def get_balance_sheet(self, stock_code):
        try:
            balance_sheet_df = self.pro.balancesheet(ts_code=stock_code)
            if balance_sheet_df.empty:
                raise ValueError("未能获取到资产负债表数据，请检查股票代码。")
            return balance_sheet_df
        except Exception as e:
            print(f"Error fetching balance sheet for {stock_code}: {str(e)[:100]}")
            return None

    def get_income_statement(self, stock_code):
        try:
            income_statement_df = self.pro.income(ts_code=stock_code)
            if income_statement_df.empty:
                raise ValueError("未能获取到利润表数据，请检查股票代码。")
            return income_statement_df
        except Exception as e:
            print(f"Error fetching income statement for {stock_code}: {str(e)[:100]}")
            return None

    def get_cash_flow(self, stock_code):
        try:
            cash_flow_df = self.pro.cashflow(ts_code=stock_code)
            if cash_flow_df.empty:
                raise ValueError("未能获取到现金流量表数据，请检查股票代码。")
            return cash_flow_df
        except Exception as e:
            print(f"Error fetching cash flow for {stock_code}: {str(e)[:100]}")
            return None

    def get_current_stock_price(self, stock_code):
        try:
            stock_price_df = self.pro.daily(ts_code=stock_code)
            current_price = stock_price_df['close'].iloc[-1]
            return current_price
        except Exception as e:
            print(f"Error fetching current stock price for {stock_code}: {str(e)[:100]}")
            return None

    def get_all_a_share_stocks(self):
        try:
            stock_list_df = self.pro.stock_basic(exchange='', list_status='L', fields='ts_code,name,market,list_date')
            if stock_list_df.empty:
                raise ValueError("未能获取到A股股票列表。")
            return stock_list_df
        except Exception as e:
            print(f"Error fetching A-share stock list: {str(e)[:100]}")
            return None
