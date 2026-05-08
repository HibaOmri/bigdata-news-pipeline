import os
import sys

# Add parent directory to path to import scrapers
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scrapers.hespress_scraper import HespressScraper
from scrapers.aljazeera_scraper import AlJazeeraScraper
from main import save_articles
from datalake.hdfs_client import setup_hdfs_directories
from datalake.bronze_layer import upload_to_bronze

def run_batch_ingestion():
    """
    Simulates a batch ingestion job that will later be orchestrated by Airflow.
    It scrapes articles and saves them to HDFS Data Lake (Bronze Layer).
    """
    print("[BATCH] Starting batch ingestion job...")
    
    # Ensure Medallion Architecture directories exist
    setup_hdfs_directories()
    
    scrapers = [
        HespressScraper(),
        AlJazeeraScraper()
    ]

    all_articles = []
    
    for scraper in scrapers:
        try:
            print(f"Scraping with {scraper.__class__.__name__}...")
            articles = scraper.run()
            all_articles.extend(articles)
        except Exception as e:
            print(f"Error scraping with {scraper.__class__.__name__}: {e}")

    # Save to local data folder (optional backup)
    filename = f"articles_batch_raw.json"
    save_articles(all_articles, filename)
    
    # Upload directly to the Bronze Layer of our Data Lake
    if all_articles:
        upload_to_bronze(all_articles, source_name="batch_ingestion")
        
    print(f"[BATCH] Job complete. {len(all_articles)} articles ingested and sent to Data Lake.")

if __name__ == "__main__":
    run_batch_ingestion()
