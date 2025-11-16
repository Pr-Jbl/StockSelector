import akshare as ak
import pandas as pd

class AkShareData:
    def get_stock_data_by_akshare(self, stock_code, start_date, end_date):
        try:
            # 去除股票代码中的后缀
            stock_code = stock_code.split('.')[0]
            
            # 获取股票历史数据
            stock_data_df = ak.stock_zh_a_hist(symbol=stock_code, period="weekly", start_date=start_date, end_date=end_date, adjust='qfq')
            
            # 检查数据是否获取成功
            if stock_data_df.empty:
                raise ValueError("未能获取到股票数据，请检查股票代码和日期范围。")
            
            return stock_data_df

        except Exception as e:
            print(f"Error fetching data for {stock_code}: {str(e)[:100]}")
            return None

    def get_balance_sheet(self, stock_code):
        try:
            stock_code = stock_code.split('.')[0]
            balance_sheet_df = ak.stock_financial_report_sina(stock=stock_code, symbol="资产负债表")
            if balance_sheet_df.empty:
                raise ValueError("未能获取到资产负债表数据，请检查股票代码。")
            return balance_sheet_df
        except ValueError as ve:
            print(f"ValueError fetching balance sheet for {stock_code}: {str(ve)}")
            return None
        except Exception as e:
            print(f"Error fetching balance sheet for {stock_code}: {str(e)[:100]}")
            return None

    def get_income_statement(self, stock_code):
        try:
            stock_code = stock_code.split('.')[0]
            income_statement_df = ak.stock_financial_report_sina(stock=stock_code, symbol="利润表")
            if income_statement_df.empty:
                raise ValueError("未能获取到利润表数据，请检查股票代码。")
            return income_statement_df
        except Exception as e:
            print(f"Error fetching income statement for {stock_code}: {str(e)[:100]}")
            return None

    def get_cash_flow(self, stock_code):
        try:
            stock_code = stock_code.split('.')[0]
            cash_flow_df = ak.stock_financial_report_sina(stock=stock_code, symbol="现金流量表")
            if cash_flow_df.empty:
                raise ValueError("未能获取到现金流量表数据，请检查股票代码。")
            return cash_flow_df
        except Exception as e:
            print(f"Error fetching cash flow for {stock_code}: {str(e)[:100]}")
            return None

    def get_current_stock_price(self, stock_code):
        try:
            stock_code = stock_code.split('.')[0]
            stock_price_df = ak.stock_zh_a_spot_em()
            current_price = stock_price_df.loc[stock_price_df['代码'] == stock_code, '最新价'].values[0]
            return current_price
        except Exception as e:
            print(f"Error fetching current stock price for {stock_code}: {str(e)[:100]}")
            return None

    def get_all_a_share_stocks(self):
        try:
            stock_list_df = ak.stock_info_a_code_name()
            if stock_list_df.empty:
                raise ValueError("未能获取到A股股票列表。")
            return stock_list_df
        except Exception as e:
            print(f"Error fetching A-share stock list: {str(e)[:100]}")
            return None