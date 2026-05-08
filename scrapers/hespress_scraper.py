from bs4 import BeautifulSoup
from .base_scraper import BaseScraper
from models.article import Article
from utils.cleaner import clean_text, detect_language
from datetime import datetime

class HespressScraper(BaseScraper):
    BASE_URL = "https://www.hespress.com" # Ajout du 'www.' pour être sûr

    def get_article_links(self):
        html = self.fetch(self.BASE_URL)
        if not html:
            return []
        
        soup = BeautifulSoup(html, "lxml")
        links = []

        # On cherche tous les liens de la page d'accueil
        for a in soup.select("a[href]"):
            href = a.get("href", "")
            # L'astuce : sur Hespress, presque tous les vrais articles se terminent par ".html"
            if href.endswith(".html") and "hespress.com" in href:
                links.append(href)

        # On enlève les doublons et on garde les 15 premiers
        return list(set(links))[:15]

    def parse_article(self, url):
        html = self.fetch(url)
        if not html:
            return None

        soup = BeautifulSoup(html, "lxml")

        titre = soup.select_one("h1")
        auteur = soup.select_one(".author, .post-author, [class*='author']")
        date_el = soup.select_one("time[datetime], [class*='date']")
        contenu_el = soup.select_one(".post-content, .article-content, [class*='content']")
        
        # On essaie de récupérer la catégorie (souvent dans un lien avec la classe 'cat-link')
        categorie_el = soup.select_one("a.cat-link, .category a")
        categorie_texte = clean_text(categorie_el.get_text()) if categorie_el else "Actualité Maroc"

        if not titre or not contenu_el:
            print(f"  [SKIP] Missing title or content at {url}")
            return None

        contenu_propre = clean_text(contenu_el.get_text(separator=" "))

        return Article(
            titre=clean_text(titre.get_text()),
            auteur=clean_text(auteur.get_text()) if auteur else "Inconnu",
            date_publication=date_el.get("datetime", "") if date_el else "",
            categorie=categorie_texte, # <-- AJOUT CRUCIAL ICI
            contenu=contenu_propre[:5000],
            source="hespress.com",
            url=url,
            langue=detect_language(contenu_propre),
            scraped_at=datetime.utcnow().isoformat()
        )