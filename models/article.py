from dataclasses import dataclass
from datetime import datetime

@dataclass
class Article:
    titre : str
    auteur : str
    date_publication : str
    categorie : str
    contenu : str
    source : str
    url : str
    langue : str
    scraped_at : str = ""

    def to_dict(self):
        return {
            "titre": self.titre,
            "auteur": self.auteur,
            "date_publication": self.date_publication,
            "categorie": self.categorie,
            "contenu": self.contenu,
            "source": self.source,
            "url": self.url,
            "langue": self.langue,
            "scraped_at": self.scraped_at or datetime.utcnow().isoformat()
        }
    