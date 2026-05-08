from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

with DAG(
    'big_data_news_pipeline',
    default_args=default_args,
    description='Pipeline Medaillon pour les articles de presse',
    schedule_interval=timedelta(hours=1), # Batch ingestion programmée toutes les heures (Requis par le prof)
    catchup=False,
) as dag:

    # Phase 1 & 2: Scraping & Ingestion (Raw to Bronze)
    scrape_and_ingest = BashOperator(
        task_id='scrape_and_ingest_bronze',
        bash_command='cd /opt/airflow/project && python ingestion/batch_ingestion.py',
    )

    # Phase 4: Nettoyage (Bronze to Silver)
    clean_data = BashOperator(
        task_id='clean_data_silver',
        bash_command='cd /opt/airflow/project && python etl/bronze_to_silver.py',
    )

    # Phase 4: Agrégation (Silver to Gold)
    aggregate_data = BashOperator(
        task_id='aggregate_data_gold',
        bash_command='cd /opt/airflow/project && python etl/silver_to_gold.py',
    )

    # Phase 5: Chargement dans le Data Warehouse
    load_warehouse = BashOperator(
        task_id='load_data_warehouse',
        bash_command='cd /opt/airflow/project && python warehouse/loader.py',
    )

    # Définition de l'ordre d'exécution (Le DAG / Pipeline)
    scrape_and_ingest >> clean_data >> aggregate_data >> load_warehouse
