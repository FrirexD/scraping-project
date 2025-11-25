from bs4 import BeautifulSoup
import requests
import json
import re
import time

import config.config  
import logs.logger 

# TODO : 
# Scraper des articles depuis un site d'actualités - done
# Extraire les informations : titre, date, résumé, URL - done
# Stocker dans POSTGRESQL avec un schéma propre -done
# Gérer la pagination (plusieurs pages d'articles) -done
# Gestion d'erreurs robuste (timeouts, pages manquantes) -done
# Rate limiting pour respecter le site - done
# self.logs pour suivre l'exécution - done
# Script réutilisable et documenté -done
# Make the scraping recusive to get the abstract of books


class Scraper():
    def __init__(self):
        self.conf = config.config.Config()
        self.logs = logs.logger.Logger()
    def fetch_page(self,page_number):
        url = self.conf.BASE_URL.format(page_number)
        try:
            self.logs.info(f"fetching the url {url}")
            result = requests.get(url, headers=self.conf.HEADERS, timeout=5)
        except requests.RequestException as e:
            self.logs.error(f"Request failed: {e}")
            return None        

        self.logs.info(f"OK code status {result.status_code}")
        soup = BeautifulSoup(result.content, "html.parser")
        return soup

    def extract_articles(self,soup):
        if soup is None:
            self.logs.error("Soup is None")
            return []
        
        articles = []
        for book in soup.find_all("article", class_="product_pod"):
            articles.append({
                "title": self.cleanup_data(book.h3.a['title']),
                "instock": self.cleanup_data(book.find("p", class_="instock availability").text),
                "price": self.cleanup_data(book.find("p", class_="price_color").text)
            })
        return articles

    def save_articles(self,articles, filename='./data/data.json'):
        self.logs.info(f"Saving into {filename}")
        try:
            with open(filename, 'w') as fp:
                json.dump({"articles": articles}, fp, indent=2)
        except IOError as e:
            self.logs.error(f"Error while writing into {filename}: {e}")
            return
        
        self.logs.info(f"Data saved into {filename}")


    def cleanup_data(self,str):
        temp_str = re.sub(r'\s+', ' ', str)
        temp_str = temp_str.replace("\u00a3","")
        return temp_str.strip()

