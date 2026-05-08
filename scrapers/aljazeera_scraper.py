from bs4 import BeautifulSoup
from .base_scraper import BaseScraper
from models.article import Article
from utils.cleaner import clean_text, detect_language
from datetime import datetime

class AlJazeeraScraper(BaseScraper):
    BASE_URL = "https://www.aljazeera.com"

    def get_article_links(self):
        html = self.fetch(f"{self.BASE_URL}/news/")
        if not html:
            return []

        soup = BeautifulSoup(html, "lxml")
        links = []
        
        # On récupère l'année en cours pour cibler les articles récents
        annee_en_cours = str(datetime.utcnow().year)

        for a in soup.select("a[href]"):
            href = a.get("href", "")
            
            # FILTRE INTELLIGENT : 
            # 1. Ça commence par "/"
            # 2. Ça contient l'année (ex: "/2026/") -> Preuve que c'est un article daté
            # 3. On exclut les "liveblog" qui polluent les données
            if href.startswith("/") and f"/{annee_en_cours}/" in href and "liveblog" not in href:
                
                # On nettoie l'URL pour enlever les paramètres de doublons (ex: ?update=4548278)
                clean_href = href.split("?")[0]
                full_url = self.BASE_URL + clean_href
                links.append(full_url)

        return list(set(links))[:15]

    def parse_article(self, url):
        html = self.fetch(url)
        if not html:
            return None

        soup = BeautifulSoup(html, "lxml")

        titre = soup.select_one("h1")
        auteur = soup.select_one(".article-author-name, [class*='author']")
        date_el = soup.select_one("time[datetime]")
        contenu_el = soup.select_one(".wysiwyg, .article-body, [class*='content']")

        if not titre or not contenu_el:
            print(f"  [SKIP] Missing title or content at {url}")
            return None

        contenu_propre = clean_text(contenu_el.get_text(separator=" "))
        
        # ASTUCE : Extraire la catégorie directement depuis l'URL
        # Exemple d'URL : https://www.aljazeera.com/economy/2026/...
        # On coupe l'URL et on récupère le mot "economy" qu'on met avec une majuscule
        try:
            chemin = url.replace(self.BASE_URL, "")
            categorie_extraite = chemin.split("/")[1].capitalize()
        except:
            categorie_extraite = "Général"

        return Article(
            titre=clean_text(titre.get_text()),
            auteur=clean_text(auteur.get_text()) if auteur else "Al Jazeera",
            date_publication=date_el.get("datetime", "") if date_el else "",
            categorie=categorie_extraite, # <--- Utilisation de la catégorie dynamique
            contenu=contenu_propre[:5000],
            source="aljazeera.com",
            url=url,
            langue=detect_language(contenu_propre),
            scraped_at=datetime.utcnow().isoformat()
        )