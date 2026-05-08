import json
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datalake.hdfs_client import get_hdfs_client
from utils.cleaner import clean_text, detect_language

def run_bronze_to_silver():
    print("[ETL] Starting Bronze to Silver transformation...")
    client = get_hdfs_client()
    bronze_dir = "/datalake/bronze"
    silver_dir = "/datalake/silver"
    
    # Ensure Silver directory exists
    if not client.status(silver_dir, strict=False):
        client.makedirs(silver_dir)
        
    try:
        # List all files in the Bronze layer
        files = client.list(bronze_dir)
        if not files:
            print("[ETL] No files found in Bronze layer.")
            return

        for filename in files:
            if not filename.endswith('.json'):
                continue
                
            bronze_filepath = f"{bronze_dir}/{filename}"
            silver_filepath = f"{silver_dir}/{filename}"
            
            # Skip if already processed
            if client.status(silver_filepath, strict=False):
                print(f"[ETL] Skipping {filename}, already exists in Silver.")
                continue
                
            print(f"[ETL] Processing {filename}...")
            
            # Read from Bronze
            with client.read(bronze_filepath, encoding='utf-8') as reader:
                data = json.load(reader)
                
            cleaned_data = []
            for article in data:
                # Basic cleaning
                article['contenu'] = clean_text(article.get('contenu', ''))
                article['titre'] = clean_text(article.get('titre', ''))
                
                # Language detection
                if not article.get('langue') or article['langue'] == 'unknown':
                    article['langue'] = detect_language(article['contenu'])
                    
                # Filtering out extremely short or empty articles
                if len(article['contenu']) > 50 and article['titre']:
                    cleaned_data.append(article)
                    
            # Write to Silver
            json_str = json.dumps(cleaned_data, ensure_ascii=False)
            with client.write(silver_filepath, encoding='utf-8') as writer:
                writer.write(json_str)
                
            print(f"[ETL] Saved {len(cleaned_data)} cleaned articles to {silver_filepath}")
            
        print("[ETL] Bronze to Silver transformation complete!")
        
    except Exception as e:
        print(f"[ETL Error] {e}")

if __name__ == "__main__":
    run_bronze_to_silver()
