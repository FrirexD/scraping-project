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
        time.sleep(1)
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