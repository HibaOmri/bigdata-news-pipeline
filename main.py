import json
import os
from scrapers.hespress_scraper import HespressScraper
from scrapers.aljazeera_scraper import AlJazeeraScraper

def save_articles(articles, filename="articles_raw.json"):
    """Save articles to a JSON file"""
    os.makedirs("data", exist_ok=True)
    filepath = os.path.join("data", filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(
            [article.to_dict() for article in articles],
            f,
            ensure_ascii=False,
            indent=2
        )
    print(f"\n[SAVED] {len(articles)} articles → {filepath}")

def main():
    scrapers = [
        HespressScraper(),
        AlJazeeraScraper(),
    ]

    all_articles = []

    for scraper in scrapers:
        articles = scraper.run()
        all_articles.extend(articles)

    print(f"\n[TOTAL] {len(all_articles)} articles collected from all sources")
    save_articles(all_articles)

if __name__ == "__main__":
    main()