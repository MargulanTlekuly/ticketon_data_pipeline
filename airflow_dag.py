import os
import sys
from datetime import datetime, timedelta
from airflow import DAG  # type: ignore
from airflow.operators.python import PythonOperator  # type: ignore

DAG_DIR = os.path.dirname(os.path.abspath(__file__))
if DAG_DIR not in sys.path:
    sys.path.insert(0, DAG_DIR)

PROJECT_ROOT = "/opt/airflow" if os.path.exists("/opt/airflow/data") else DAG_DIR
os.chdir(PROJECT_ROOT)

from src.scraper import scrape_ticketon
from src.cleaner import clean_data
from src.loader import load_to_db

default_args = {
    'owner': 'bekarys_maksat_margulan',
    'depends_on_past': False,
    'start_date': datetime(2026, 11, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='ticketon_data_pipeline',
    default_args=default_args,
    description='End-to-end ETL pipeline for Ticketon.kz events',
    schedule_interval=timedelta(days=1),
    catchup=False,
    tags=['ticketon', 'etl', 'final_project']
) as dag:

    scrape_task = PythonOperator(
        task_id='scrape_ticketon_events',
        python_callable=scrape_ticketon,
    )

    clean_task = PythonOperator(
        task_id='clean_and_preprocess_events',
        python_callable=clean_data,
    )

    load_task = PythonOperator(
        task_id='load_events_to_sqlite',
        python_callable=load_to_db,
    )

    scrape_task >> clean_task >> load_task