from google.cloud import bigquery
import pandas as pd
import os
from analyze_rize import get_client, FULL_TABLE

def export_monthly_data():
    client = get_client()
    print(f"Fetching data from {FULL_TABLE}...")
    
    # 全データを取得
    query = f"SELECT * FROM `{FULL_TABLE}`"
    df = client.query(query).to_dataframe()
    
    # Start_Timeをdatetime型に変換
    df['Start_Time'] = pd.to_datetime(df['Start_Time'])
    
    # 月情報を抽出 (YYYY-MM)
    df['month'] = df['Start_Time'].dt.strftime('%Y-%m')
    
    # 出力ディレクトリの作成
    output_dir = "rize_monthly_data"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created directory: {output_dir}")
    
    # メンバー(Assignee_Name)と月(month)でグループ化して保存
    # メンバー名が空の場合は "Unknown" とする
    df['Assignee_Name'] = df['Assignee_Name'].fillna('Unknown')
    
    grouped = df.groupby(['Assignee_Name', 'month'])
    
    for (member, month), group in grouped:
        # ファイル名に使用できない文字を置換
        safe_member = "".join([c for c in member if c.isalnum() or c in (' ', '_', '-')]).strip()
        filename = f"{safe_member}_{month}.csv"
        filepath = os.path.join(output_dir, filename)
        
        # 不要な列（一時的に作ったmonthなど）を削除して保存
        export_df = group.drop(columns=['month'])
        export_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        print(f"Saved: {filepath}")

if __name__ == "__main__":
    export_monthly_data()
