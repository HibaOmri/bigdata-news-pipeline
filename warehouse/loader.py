import os
import sys
import pandas as pd
from sqlalchemy import create_engine, text
from io import BytesIO

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from datalake.hdfs_client import get_hdfs_client

# PostgreSQL connection string
DB_URL = "postgresql://admin:password123@localhost:5432/data_warehouse"

def load_gold_to_warehouse():
    print("[WAREHOUSE] Starting data load from HDFS Gold layer to PostgreSQL...")
    engine = create_engine(DB_URL)
    client = get_hdfs_client()
    gold_dir = "/datalake/gold"
    
    # 1. Initialize Database Schema
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    try:
        with open(schema_path, 'r') as file:
            schema_sql = file.read()
        
        with engine.begin() as conn:
            for statement in schema_sql.split(';'):
                if statement.strip():
                    conn.execute(text(statement))
        print("[WAREHOUSE] Database schema initialized successfully.")
    except Exception as e:
        print(f"[WAREHOUSE Error] Failed to execute schema.sql: {e}")
        return

    # 2. Load Tables
    tables_to_load = [
        ('articles_par_jour.csv', 'articles_par_jour'),
        ('articles_par_theme.csv', 'articles_par_theme'),
        ('articles_par_source.csv', 'articles_par_source'),
        ('articles_par_pays.csv', 'articles_par_pays'),
        ('mots_cles_frequents.csv', 'mots_cles_frequents')
    ]
    
    for filename, table_name in tables_to_load:
        filepath = f"{gold_dir}/{filename}"
        try:
            # Check if file exists in HDFS
            if not client.status(filepath, strict=False):
                print(f"[WAREHOUSE] Warning: File not found in HDFS: {filepath}")
                continue
                
            # Read CSV bytes from HDFS into Pandas DataFrame
            with client.read(filepath) as reader:
                df = pd.read_csv(BytesIO(reader.read()))
                
            # Load into PostgreSQL. We use if_exists='append' because the schema.sql already DROPPED/CREATED it cleanly
            df.to_sql(table_name, engine, if_exists='append', index=False)
            print(f"[WAREHOUSE] Successfully loaded {len(df)} rows into table '{table_name}'")
            
        except Exception as e:
            print(f"[WAREHOUSE Error] Failed to load {filename}: {e}")
            
    print("[WAREHOUSE] Load to Data Warehouse complete!")

if __name__ == "__main__":
    load_gold_to_warehouse()
