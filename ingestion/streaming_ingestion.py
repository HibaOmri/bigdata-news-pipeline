import json
import time
from confluent_kafka import Producer
import sys
import os

# Add parent directory to path to import scrapers
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scrapers.hespress_scraper import HespressScraper
from scrapers.aljazeera_scraper import AlJazeeraScraper

# Kafka configuration
KAFKA_BROKER = 'localhost:9092'
KAFKA_TOPIC = 'articles_stream'

def delivery_report(err, msg):
    """ Called once for each message produced to indicate delivery result. """
    if err is not None:
        print(f'[ERROR] Message delivery failed: {err}')
    else:
        print(f'[SUCCESS] Message delivered to {msg.topic()} [{msg.partition()}]')

def stream_articles():
    # Initialize Kafka Producer
    producer_conf = {'bootstrap.servers': KAFKA_BROKER}
    producer = Producer(producer_conf)

    scrapers = [
        HespressScraper(),
        AlJazeeraScraper()
    ]

    print("[STREAMING] Starting real-time ingestion to Kafka...")
    
    for scraper in scrapers:
        try:
            print(f"Scraping with {scraper.__class__.__name__}...")
            articles = scraper.run()
            for article in articles:
                # Convert Article dataclass to dictionary, then to JSON string
                article_data = json.dumps(article.to_dict(), ensure_ascii=False)
                
                # Send to Kafka
                producer.produce(
                    topic=KAFKA_TOPIC, 
                    value=article_data.encode('utf-8'), 
                    callback=delivery_report
                )
                
                # Poll for delivery events
                producer.poll(0)
                
                # Simulate real-time delay (2 seconds per article)
                time.sleep(2)
        except Exception as e:
            print(f"Error scraping with {scraper.__class__.__name__}: {e}")

    # Wait for any outstanding messages to be delivered
    print("\n[STREAMING] Waiting for outstanding messages to be delivered...")
    producer.flush()
    print("[STREAMING] Ingestion complete.")

if __name__ == "__main__":
    stream_articles()
