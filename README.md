# Book Scraper with PostgreSQL

A robust web scraper for [books.toscrape.com](http://books.toscrape.com) that extracts book information and stores it in a PostgreSQL database with full ACID compliance.

## Features

- Web scraping with BeautifulSoup4
- PostgreSQL database integration with ACID transactions
- Duplicate detection and prevention
- Pagination support
- Rate limiting to respect target website
- Comprehensive logging system
- Error handling for network failures
- Docker Compose setup for easy database deployment
- JSON export capability

## Project Structure

```
scraping/
├── config/
│   └── config.py          # Configuration settings
├── db/
│   ├── database.py        # Database handler with ACID compliance
│   └── init.sql          # Database initialization script
├── logs/
│   ├── logger.py         # Logging system
│   └── scraper.log       # Log file (generated)
├── robots/
│   └── scraper.py        # Web scraping logic
├── data/
│   └── data.json         # Exported scraped data (generated)
├── main.py               # Application entry point
├── docker-compose.yml    # Docker configuration for PostgreSQL
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables (not in git)
└── README.md            # This file
```

## Prerequisites

- Python 3.8+
- Docker and Docker Compose (for database)
- pip (Python package manager)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/FrirexD/scraping-project.git
cd scraping
```

### 2. Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```bash
DB_USER=USER_NAME
DB_PASSWORD=YOUR_PASSWORD
DB_NAME=bibliotheque
DATABASE_URL=postgresql://USER_NAME:YOUR_PASSWORD@localhost:5432/bibliotheque
```

### 5. Start PostgreSQL database

```bash
docker-compose --env-file .env up -d
```

Verify the database is running:

```bash
docker ps
```

## Usage

### Basic Usage

Run the scraper:

```bash
python main.py
```

This will:
1. Connect to the PostgreSQL database
2. Create tables if they don't exist
3. Scrape pages 1-5 of books.toscrape.com
4. Store unique books in the database
5. Export results to `data/data.json`
6. Display all stored books

### Configuration

Edit [config/config.py](config/config.py) to customize:

```python
class Config:
    BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
    MAX_PAGES = 5              # Number of pages to scrape
    DELAY_BETWEEN_REQUESTS = 1 # Seconds between requests

    HEADERS = {
        'User-Agent': '...',
        # ...
    }
```

## Database Schema

### Articles Table

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| title | VARCHAR(500) | UNIQUE, NOT NULL |
| instock | VARCHAR(50) | |
| price | VARCHAR(20) | |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |

**Indexes:**
- `idx_articles_title` on `title` for faster lookups

## ACID Compliance

The database module ensures ACID properties:

- **Atomicity**: All operations in a transaction succeed or all fail
- **Consistency**: UNIQUE constraint on titles prevents duplicates
- **Isolation**: Transactions are isolated using `autocommit=False`
- **Durability**: PostgreSQL guarantees data persistence after commit

Example transaction pattern:

```python
with database.transaction() as cursor:
    cursor.execute("INSERT INTO articles ...")
    # Automatically commits on success, rollbacks on error
```

## Logging

Logs are written to:
- Console: INFO level and above
- File (`logs/scraper.log`): DEBUG level and above

Log format:
```
2025-11-25 10:30:45,123 - scraper - INFO - Fetching page 1
```

## Error Handling

The scraper handles:
- Network timeouts (5 second timeout)
- HTTP errors (non-200 status codes)
- Missing HTML elements
- Database connection failures
- File write errors

All errors are logged.

## API Reference

### Scraper Class

```python
from robots.scraper import Scraper

scraper = Scraper()
```

#### Methods

- `fetch_page(page_number)` - Fetch HTML from a page
- `extract_articles(soup)` - Extract book data from HTML
- `save_articles(articles, filename)` - Export to JSON
- `cleanup_data(text)` - Clean extracted text

### Database Class

```python
from db.database import Database

db = Database()
db.connect()
```

#### Methods

- `create_tables()` - Create database schema
- `insert_articles(articles)` - Insert articles with duplicate detection
- `insert_articles_batch(articles)` - Batch insert for performance
- `get_all_articles()` - Retrieve all stored articles
- `article_exists(title)` - Check if article exists
- `close()` - Close database connection

### Logger Class

```python
from logs.logger import Logger

logger = Logger(name="scraper", log_file="./logs/scraper.log")
```

#### Methods

- `info(message)` - Log info message
- `warning(message)` - Log warning
- `error(message)` - Log error
- `debug(message)` - Log debug information

## Development

### Running Tests

```bash
# TODO: Add tests
pytest
```

### Stop Database

```bash
docker-compose down        # Stop and remove container
docker-compose down -v     # Also remove data volume
```

### Rate limiting / Getting blocked

Increase `DELAY_BETWEEN_REQUESTS` in [config/config.py](config/config.py):

```python
DELAY_BETWEEN_REQUESTS = 2  # or higher
```

## Future Improvements

- [ ] Recursive scraping to get book details and abstracts
- [ ] Command-line arguments for configuration
- [ ] Unit and integration tests
- [ ] Data validation and schema enforcement
- [ ] Support for multiple target websites
- [ ] Incremental scraping (only new books)
- [ ] Better error recovery and retry logic
- [ ] Performance monitoring and metrics

## License

MIT License

## Author

FrirexD

