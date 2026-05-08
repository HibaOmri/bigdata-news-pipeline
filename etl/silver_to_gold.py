import json
import os
import sys
import pandas as pd
import re
from collections import Counter

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datalake.hdfs_client import get_hdfs_client

def run_silver_to_gold():
    print("[ETL] Starting Silver to Gold aggregation (Aligning with Professor's Guide)...")
    client = get_hdfs_client()
    silver_dir = "/datalake/silver"
    gold_dir = "/datalake/gold"
    
    # Ensure Gold directory exists
    if not client.status(gold_dir, strict=False):
        client.makedirs(gold_dir)
        
    try:
        files = client.list(silver_dir)
        if not files:
            print("[ETL] No files found in Silver layer.")
            return

        all_articles = []
        for filename in files:
            if not filename.endswith('.json'):
                continue
                
            silver_filepath = f"{silver_dir}/{filename}"
            with client.read(silver_filepath, encoding='utf-8') as reader:
                data = json.load(reader)
                all_articles.extend(data)
                
        if not all_articles:
            print("[ETL] No data to aggregate in Silver layer.")
            return
            
        # Load into Pandas DataFrame
        df = pd.DataFrame(all_articles)
        
        # 1. Articles par jour (Tendances news)
        # We use scraped_at for reliability if date_publication is messy
        df['jour'] = pd.to_datetime(df['scraped_at']).dt.date
        articles_par_jour = df.groupby('jour').size().reset_index(name='nombre_articles')
        
        # 2. Articles par thème (Top sujets)
        articles_par_theme = df.groupby('categorie').size().reset_index(name='nombre_articles')
        
        # 3. Nombre articles par source
        articles_par_source = df.groupby('source').size().reset_index(name='nombre_articles')
        
        # 4. Articles par pays
        pays_mapping = {
            'Hespress': 'Maroc',
            'Akhbarona': 'Maroc',
            'Lakom': 'Maroc',
            'Barlamane': 'Maroc',
            'Al Jazeera': 'International (Qatar)',
            'CNN': 'USA',
            'BBC News': 'Royaume-Uni',
            'Reuters': 'International (UK)'
        }
        df['pays'] = df['source'].map(pays_mapping).fillna('Autre')
        articles_par_pays = df.groupby('pays').size().reset_index(name='nombre_articles')
        
        # 5. Mots clés les plus fréquents (Tendances / Fake News detection basics)
        # Combine all titles, extract words with 5+ characters to filter out basic stop words
        all_titles = " ".join(df['titre'].dropna())
        words = re.findall(r'\b\w{5,}\b', all_titles.lower())
        top_keywords = Counter(words).most_common(50)
        mots_cles_df = pd.DataFrame(top_keywords, columns=['mot_cle', 'frequence'])
        
        # Helper to write DataFrame to CSV in HDFS
        def save_df_to_hdfs(dataframe, filename):
            filepath = f"{gold_dir}/{filename}"
            csv_string = dataframe.to_csv(index=False)
            
            if client.status(filepath, strict=False):
                client.delete(filepath)
                
            with client.write(filepath, encoding='utf-8') as writer:
                writer.write(csv_string)
            print(f"[ETL] Saved {filename} to HDFS")
            
        # Execute saves matching the Professor's guide
        save_df_to_hdfs(articles_par_jour, 'articles_par_jour.csv')
        save_df_to_hdfs(articles_par_theme, 'articles_par_theme.csv')
        save_df_to_hdfs(articles_par_source, 'articles_par_source.csv')
        save_df_to_hdfs(articles_par_pays, 'articles_par_pays.csv')
        save_df_to_hdfs(mots_cles_df, 'mots_cles_frequents.csv')
        
        print("[ETL] Silver to Gold aggregation complete!")
        
    except Exception as e:
        print(f"[ETL Error] {e}")

if __name__ == "__main__":
    run_silver_to_gold()
