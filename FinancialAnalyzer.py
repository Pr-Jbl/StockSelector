class FinancialAnalyzer:
    def __init__(self, balance_sheet, income_statement, cash_flow, market_price=None):
        self.balance = balance_sheet       # 资产负债表数据
        self.income = income_statement      # 利润表数据
        self.cash = cash_flow               # 现金流量表数据
        self.market_price = market_price    # 当前股价（用于PE计算）

    # 资产负债表分析
    def analyze_balance_sheet(self):
        try:
            goodwill_ratio = self.balance.get('goodwill',0) / self.balance['total_assets']
            current_ratio = self.balance['current_assets'] / self.balance['current_liabilities']
            return goodwill_ratio < 0.2 and current_ratio > 2
        except Exception as e:
            print(f"Error analyzing balance sheet: {e}")
            return False

    # 利润表分析
    def analyze_income_statement(self):
        try:
            revenue_growth = (self.income['revenue'] - self.income.get('last_revenue',0)) / self.income.get('last_revenue',1)
            gross_margin = (self.income['revenue'] - self.income['cogs']) / self.income['revenue']
            net_margin = self.income['net_income'] / self.income['revenue']
            return revenue_growth > 0.1 and gross_margin > 0.3
        except Exception as e:
            print(f"Error analyzing income statement: {e}")
            return False

    # 现金流量分析
    def analyze_cash_flow(self):
        try:
            cash_quality = self.cash['operating_cash'] / self.income['net_income'] if self.income['net_income'] else 0
            return 0.8 < cash_quality < 1.2
        except Exception as e:
            print(f"Error analyzing cash flow: {e}")
            return False

    # 综合财务比率分析
    def financial_ratios(self):
        try:
            pe_ratio = self.market_price / (self.income['net_income']/self.balance['total_shares']) if self.market_price else None
            roe = self.income['net_income'] / self.balance['equity']
            debt_ratio = self.balance['total_liabilities'] / self.balance['total_assets']
            return pe_ratio < 30 and roe > 0.15 and debt_ratio < 0.7
        except Exception as e:
            print(f"Error analyzing financial ratios: {e}")
            return False

    # 新增函数，返回所有分析结果
    def analyze_all(self):
        try:
            return self.analyze_balance_sheet() and self.analyze_income_statement() and self.analyze_cash_flow() and self.financial_ratios()
        except Exception as e:
            print(f"Error analyzing all financial data: {e}")
            return False
