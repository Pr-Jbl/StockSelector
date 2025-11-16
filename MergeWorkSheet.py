import pandas as pd

def combine_worksheets():
    # 读取 .xlsx 文件
    xlsx_file = pd.ExcelFile('stock_list.csv.xlsx')

    # 创建一个空的 DataFrame 用于存储所有数据
    all_data = pd.DataFrame()

    # 遍历每个工作表并合并数据
    for sheet_name in xlsx_file.sheet_names:
        df = pd.read_excel(xlsx_file, sheet_name=sheet_name)
        all_data = pd.concat([all_data, df], ignore_index=True)

    # 保存合并后的数据为 CSV 文件
    all_data.to_csv('combined_data.csv', index=False, encoding='utf-8-sig')

    print("所有工作表已合并并保存为 combined_data.csv！")

if __name__ == '__main__':
    combine_worksheets()