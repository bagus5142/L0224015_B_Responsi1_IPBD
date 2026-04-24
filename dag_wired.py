from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import requests
import pandas as pd
from sqlalchemy import create_engine
import logging

DB_USER = "agus"
DB_PASS = "mandat13"
DB_NAME = "wired_db"
DB_HOST = "host.docker.internal" 
DB_PORT = "5432"

# 1. TASK 1: Fetch Data dari API FastAPI
def fetch_api_data(**kwargs):
    api_url = "http://host.docker.internal:8000/articles"
    logging.info(f"Mengambil data dari API: {api_url}")
    
    try:
        response = requests.get(api_url, timeout=15)
        response.raise_for_status()
        articles = response.json()
        
        if isinstance(articles, dict):
            articles = articles.get("articles", [])
            
        logging.info(f"Berhasil menarik {len(articles)} data dari API.")
        return articles 
    except Exception as e:
        logging.error(f"Gagal mengambil data API: {e}")
        raise

# 2. TASK 2: Transformasi Data
def transform_data(**kwargs):
    ti = kwargs['ti']
    articles = ti.xcom_pull(task_ids='fetch_api_data')
    
    if not articles:
        raise ValueError("Data kosong, tidak bisa lanjut transformasi.")

    transformed_articles = []
    for item in articles:
        try:
            clean_date = item['scraped_at'].replace('Z', '').replace('T', ' ')
            dt_obj = datetime.fromisoformat(clean_date)
            item['scraped_at_final'] = dt_obj.strftime('%Y-%m-%d %H:%M:%S')
        except:
            item['scraped_at_final'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        if 'description' not in item or not item['description']:
            item['description'] = "No description available"
            
        transformed_articles.append(item)
        
    return transformed_articles

# 3. TASK 3: Load ke PostgreSQL
def load_to_db(**kwargs):
    ti = kwargs['ti']
    articles = ti.xcom_pull(task_ids='transform_data')

    db_uri = f'postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    engine = create_engine(db_uri)
    
    try:
        df = pd.DataFrame(articles)
        
        if 'scraped_at_final' in df.columns:
            df['scraped_at'] = df['scraped_at_final']
            cols_to_keep = ['title', 'url', 'description', 'author', 'scraped_at']
            df = df[cols_to_keep]

        df.to_sql('wired_articles', engine, if_exists='replace', index=False)
        
        logging.info(f"SUKSES! {len(df)} data masuk ke tabel 'wired_articles' di database {DB_NAME}.")
        
    except Exception as e:
        logging.error(f"Gagal koneksi ke Postgres: {e}")
        raise

# --- DEFINISI DAG ---
default_args = {
    'owner': 'Agus_L0224015',
    'start_date': datetime(2026, 4, 24),
    'retries': 1,
    'retry_delay': timedelta(minutes=2),
}

with DAG(
    dag_id='wired_etl_agus_v1',
    default_args=default_args,
    schedule=None,
    catchup=False,
    tags=['RESPONSI']
) as dag:

    t1 = PythonOperator(task_id='fetch_api_data', python_callable=fetch_api_data)
    t2 = PythonOperator(task_id='transform_data', python_callable=transform_data)
    t3 = PythonOperator(task_id='load_to_db', python_callable=load_to_db)

    t1 >> t2 >> t3