"""
BigQuery テーブル「rize」の分析スクリプト

使い方:
  1. 下の PROJECT_ID, DATASET_ID を自分の環境に合わせて変更
  2. `pip install -r requirements.txt`
  3. `gcloud auth application-default login` で認証
  4. `python analyze_rize.py`
"""

from google.cloud import bigquery
from google.api_core.exceptions import Forbidden
import pandas as pd

# ========== ここを自分の環境に合わせて変更 ==========
PROJECT_ID = "standard-operation"
DATASET_ID = "operation"
# テーブル参照: standard-operation.operation.rize
# ==================================================

TABLE_ID = "rize"
FULL_TABLE = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"


def get_client():
    return bigquery.Client(project=PROJECT_ID)


def fetch_table_schema(client):
    """テーブルスキーマ（列名・型）を取得"""
    table = client.get_table(FULL_TABLE)
    return [(f.name, f.field_type) for f in table.schema]


def run_analysis(client):
    """rize テーブルの基本分析"""
    print(f"=== テーブル: {FULL_TABLE} の分析 ===\n")

    # 1. スキーマ確認
    print("【1】スキーマ（列一覧）")
    schema = fetch_table_schema(client)
    for name, dtype in schema:
        print(f"  - {name}: {dtype}")
    print()

    # 2. 行数～4. 統計（クエリ実行は Drive 権限が必要な場合がある）
    try:
        query_count = f"SELECT COUNT(*) AS cnt FROM `{FULL_TABLE}`"
        df_count = client.query(query_count).to_dataframe()
        n_rows = df_count["cnt"].iloc[0]
        print(f"【2】総行数: {n_rows:,}")
        print()

        # 3. 先頭10行のプレビュー
        print("【3】先頭10行")
        query_preview = f"SELECT * FROM `{FULL_TABLE}` LIMIT 10"
        df_preview = client.query(query_preview).to_dataframe()
        print(df_preview.to_string())
        print()

        # 4. 基本統計（数値列があれば）
        numeric_cols = [name for name, dtype in schema if dtype in ("INT64", "FLOAT64", "NUMERIC", "INTEGER", "FLOAT")]
        if numeric_cols:
            cols_str = ", ".join(numeric_cols)
            query_stats = f"SELECT {cols_str} FROM `{FULL_TABLE}`"
            df_stats = client.query(query_stats).to_dataframe()
            print("【4】数値列の基本統計")
            print(df_stats.describe().to_string())
        else:
            print("【4】数値型の列はありません（スキーマのみ表示済み）")
        return df_preview

    except Forbidden as e:
        if "Drive" in str(e) or "Drive credentials" in str(e):
            print("【2】以降をスキップしました")
            print()
            print("⚠️  このテーブルは Google Drive 上のデータを参照しています。")
            print("   データの取得には、Drive のファイル／フォルダへのアクセス権限が必要です。")
            print()
            print("対処方法:")
            print("  1. テーブルを作った人または GCP 管理者に依頼し、")
            print("     参照元の Drive ファイル／フォルダをあなたの Google アカウントと「共有」してもらう")
            print("  2. 共有後、もう一度: python analyze_rize.py")
            print()
        else:
            raise
        return None


if __name__ == "__main__":
    client = get_client()
    run_analysis(client)
