"""
BigQuery テーブル「rize」の クライアント別 時間・請求額 集計

実行: python analyze_rize_by_client.py
"""

from google.cloud import bigquery
from google.api_core.exceptions import Forbidden
import pandas as pd

PROJECT_ID = "standard-operation"
DATASET_ID = "operation"
FULL_TABLE = f"{PROJECT_ID}.{DATASET_ID}.rize"


def main():
    client = bigquery.Client(project=PROJECT_ID)

    query = f"""
    SELECT
      COALESCE(Client_Name, '（クライアントなし・内部等）') AS Client_Name,
      COUNT(*) AS 件数,
      SUM(Length__seconds_) AS 合計時間_秒,
      ROUND(SUM(Billable_Amount), 2) AS 請求額合計
    FROM `{FULL_TABLE}`
    GROUP BY Client_Name
    ORDER BY 請求額合計 DESC
    """

    try:
        df = client.query(query).to_dataframe()
    except Forbidden as e:
        if "Drive" in str(e) or "Drive credentials" in str(e):
            print("⚠️ Drive へのアクセス権限がありません。共有設定などを確認してください。")
            return
        raise

    # 時間を読みやすくする列を追加
    df["合計時間"] = df["合計時間_秒"].apply(
        lambda x: f"{int(x)//3600}時間{(int(x)%3600)//60}分" if pd.notna(x) else "-"
    )

    print("=== クライアント別：時間・請求額 ===\n")
    print(df[["Client_Name", "件数", "合計時間", "請求額合計"]].to_string(index=False))
    print()
    print(f"合計件数: {df['件数'].sum():,} 件")
    print(f"請求額総計: {df['請求額合計'].fillna(0).sum():,.2f} 円")


if __name__ == "__main__":
    main()
