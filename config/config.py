"""
Configuration module for the web scraper.

Contains all scraping parameters, HTTP headers, and database settings.
Modify values in this class to customize scraper behavior.
"""

class Config:
    BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
    MAX_PAGES = 5  # Limiter pour les tests
    DELAY_BETWEEN_REQUESTS = 1  # secondes

    # Headers pour simuler un navigateur
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7',
    }

    # Base de données
    DB_PATH = "data/articles.db"