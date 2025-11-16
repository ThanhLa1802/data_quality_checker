from airflow import DAG
import json
import shutil
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import pandas as pd
import os
import sys
sys.path.append("/opt/airflow")
sys.path.append("/opt/airflow/app")
from app.utils.s3 import get_s3_client
from app.etl.utils import run_etl
from app.etl.report import generate_html_report



# CONFIG
S3_BUCKET = os.getenv("S3_BUCKET", "my-data-quality-bucket-thanh")
LOCAL_DIR = "/tmp/daily_files"
LOCAL_REPORT_DIR = "/tmp/reports"

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2025, 11, 14),
    'retries': 1,
    'retry_delay': timedelta(minutes=2)
}

dag = DAG(
    'data_quality_checker',
    default_args=default_args,
    description='ETL + AI Data Quality Checker DAG',
    schedule_interval='@daily',  # Chạy mỗi ngày, thay đổi tuỳ ý
    catchup=False
)

# -------------------------
# FUNCTIONS
# -------------------------
def download_daily_files(**kwargs):
    execution_date = kwargs.get("execution_date")
    date_str = execution_date.strftime("%Y/%m/%d")  # 2025/11/14
    s3_prefix = f"uploads/{date_str}/"              # folder ngày

    s3 = get_s3_client()
     # xóa folder cũ nếu có
    if os.path.exists(LOCAL_DIR):
        shutil.rmtree(LOCAL_DIR)
    os.makedirs(LOCAL_DIR, exist_ok=True)

    # Liệt kê tất cả file trong folder ngày đó
    response = s3.list_objects_v2(Bucket=S3_BUCKET, Prefix=s3_prefix)
    if 'Contents' not in response:
        print(f"No files found in {s3_prefix}")
        return

    for obj in response['Contents']:
        key = obj['Key']
        filename = os.path.join(LOCAL_DIR, os.path.basename(key))
        s3.download_file(S3_BUCKET, key, filename)
        print(f"Downloaded {key} to {filename}")

def run_etl_validate(**kwargs):
    # tạo folder report nếu chưa có
    if os.path.exists(LOCAL_REPORT_DIR):
        shutil.rmtree(LOCAL_REPORT_DIR)
    os.makedirs(LOCAL_REPORT_DIR, exist_ok=True)

    # Lấy danh sách tất cả file trong thư mục download
    files = [f for f in os.listdir(LOCAL_DIR) if os.path.isfile(os.path.join(LOCAL_DIR, f))]
    
    if not files:
        print("No files found to process.")
        return

    for filename in files:
        file_path = os.path.join(LOCAL_DIR, filename)
        
        # chạy ETL + validate (hàm run_etl bạn đã có)
        report = run_etl(file_path)

        # lưu JSON report
        json_path = os.path.join(LOCAL_REPORT_DIR, f"{filename}.report.json")
        with open(json_path, "w") as f:
            json.dump(report, f, indent=4)

        # lưu HTML report
        html_path = os.path.join(LOCAL_REPORT_DIR, f"{filename}.report.html")
        generate_html_report(report, html_path)

        print(f"Processed {filename}: JSON -> {json_path}, HTML -> {html_path}")

def upload_reports_to_s3(**kwargs):
    # Lấy ngày chạy DAG
    execution_date = kwargs.get("execution_date")
    date_str = execution_date.strftime("%Y-%m-%d")
    
  
    s3_prefix = f"reports/{date_str}/"   # folder trên S3
    
    s3 = get_s3_client()
    
    if not os.path.exists(LOCAL_REPORT_DIR):
        print(f"No reports found in {LOCAL_REPORT_DIR}")
        return

    # upload từng file
    for filename in os.listdir(LOCAL_REPORT_DIR):
        file_path = os.path.join(LOCAL_REPORT_DIR, filename)
        if os.path.isfile(file_path):
            s3_key = f"{s3_prefix}{filename}"
            s3.upload_file(file_path, S3_BUCKET, s3_key)
            print(f"Uploaded {file_path} -> s3://{S3_BUCKET}/{s3_key}")

# -------------------------
# TASKS
# -------------------------
t1 = PythonOperator(
    task_id='download_csv',
    python_callable=download_daily_files,
    dag=dag
)

t2 = PythonOperator(
    task_id='etl_validate',
    python_callable=run_etl_validate,
    dag=dag
)

t3 = PythonOperator(
    task_id='upload_report',
    python_callable=upload_reports_to_s3,
    dag=dag
)

# DAG dependencies
t1 >> t2 >> t3
