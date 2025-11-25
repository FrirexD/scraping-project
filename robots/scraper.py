"""
Web scraper module for books.toscrape.com

This module provides a Scraper class that fetches book data from books.toscrape.com,
extracts relevant information (title, stock status, price), and saves the results
to JSON files.

Features:
    - HTTP request handling with timeout
    - HTML parsing with BeautifulSoup
    - Data cleaning and normalization
    - Robust error handling
    - Comprehensive logging

Example:
    scraper = Scraper()
    soup = scraper.fetch_page(1)
    articles = scraper.extract_articles(soup)
    scraper.save_articles(articles, 'output.json')
"""

from bs4 import BeautifulSoup
import requests
import json
import re

import config.config
import logs.logger


class Scraper:
    """
    Web scraper for books.toscrape.com

    This class handles fetching web pages, parsing HTML, extracting book data,
    and saving results to JSON files.

    Attributes:
        conf (Config): Configuration object with scraping parameters
        logs (Logger): Logger instance for tracking operations
    """

    def __init__(self):
        """Initialize the scraper with configuration and logger."""
        self.conf = config.config.Config()
        self.logs = logs.logger.Logger()

    def fetch_page(self, page_number):
        """
        Fetch and parse a specific page from the target website.

        Args:
            page_number (int): Page number to fetch

        Returns:
            BeautifulSoup: Parsed HTML content, or None if request fails

        Raises:
            None: Exceptions are caught and logged, returns None on error
        """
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

    def extract_articles(self, soup):
        """
        Extract book information from parsed HTML.

        Args:
            soup (BeautifulSoup): Parsed HTML content

        Returns:
            list[dict]: List of dictionaries containing book data with keys:
                - title (str): Book title
                - instock (str): Stock availability status
                - price (str): Book price

        Example:
            [
                {
                    "title": "A Light in the Attic",
                    "instock": "In stock",
                    "price": "51.77"
                }
            ]
        """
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

    def save_articles(self, articles, filename='./data/data.json'):
        """
        Save extracted articles to a JSON file.

        Args:
            articles (list[dict]): List of article dictionaries
            filename (str): Output file path (default: './data/data.json')

        Returns:
            None

        Note:
            Creates a JSON file with the structure: {"articles": [...]}
            Logs errors if file writing fails
        """
        self.logs.info(f"Saving into {filename}")
        try:
            with open(filename, 'w') as fp:
                json.dump({"articles": articles}, fp, indent=2)
        except IOError as e:
            self.logs.error(f"Error while writing into {filename}: {e}")
            return

        self.logs.info(f"Data saved into {filename}")

    def cleanup_data(self, text):
        """
        Clean and normalize extracted text data.

        Removes extra whitespace, currency symbols, and trims the string.

        Args:
            text (str): Raw text to clean

        Returns:
            str: Cleaned and normalized text

        Example:
            >>> cleanup_data("  A Light\\n  in the Attic  ")
            "A Light in the Attic"
        """
        temp_str = re.sub(r'\s+', ' ', text)
        temp_str = temp_str.replace("\u00a3", "")
        return temp_str.strip()

