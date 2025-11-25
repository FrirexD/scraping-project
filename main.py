"""
Main entry point for the book scraper application.

This script orchestrates the scraping process by:
1. Initializing database connection
2. Creating necessary tables
3. Scraping multiple pages of books
4. Storing results in PostgreSQL with duplicate detection
5. Exporting data to JSON
6. Displaying stored results

Usage:
    python main.py

Configuration:
    Edit config/config.py to adjust:
    - MAX_PAGES: Number of pages to scrape
    - DELAY_BETWEEN_REQUESTS: Rate limiting delay
    - BASE_URL: Target website URL

Environment:
    Ensure .env file contains DATABASE_URL with PostgreSQL connection string
"""

import time

import robots.scraper
import config.config
import db.database


def main():
    database = db.database.Database()
    conf = config.config.Config()
    scraper = robots.scraper.Scraper()
    database.connect()
    database.create_tables()

    pages_infos = []
    for i in range (1,conf.MAX_PAGES+1):
        soup = scraper.fetch_page(i)
        time.sleep(conf.DELAY_BETWEEN_REQUESTS)
        info= scraper.extract_articles(soup)
        pages_infos+= info
        database.insert_articles(info)

    scraper.save_articles(pages_infos)
    
    data = database.get_all_articles()
    for x in data : 
        print(x)
    database.close()

if __name__ == "__main__":
    main()