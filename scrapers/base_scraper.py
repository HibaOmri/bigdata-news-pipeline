import requests
import time
import random
from abc import ABC, abstractmethod
from fake_useragent import UserAgent

class BaseScraper(ABC):
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()

    def get_headers(self):
        return {
            "User-Agent": self.ua.random,
            "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
            "Accept": "text/html,application/xhtml+xml",
        }

    def fetch(self, url):
        try:
            response = self.session.get(
                url,
                headers=self.get_headers(),
                timeout=10
            )
            response.raise_for_status()
            time.sleep(random.uniform(1, 3))
            return response.text
        except Exception as e:
            print(f"[ERROR] Failed to fetch {url}: {e}")
            return None

    @abstractmethod
    def get_article_links(self):
        """Each scraper must implement this — returns a list of article URLs"""
        pass

    @abstractmethod
    def parse_article(self, url):
        """Each scraper must implement this — returns an Article object"""
        pass

    def run(self):
        print(f"[{self.__class__.__name__}] Starting scraping...")
        links = self.get_article_links()
        print(f"[{self.__class__.__name__}] Found {len(links)} links")

        articles = []
        for url in links:
            print(f"  → Scraping: {url}")
            article = self.parse_article(url)
            if article:
                articles.append(article)

        print(f"[{self.__class__.__name__}] Done — {len(articles)} articles collected")
        return articles