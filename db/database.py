"""
PostgreSQL database module with ACID compliance.

This module provides a Database class that manages connections to PostgreSQL,
handles transactions with ACID properties, and provides methods for storing
and retrieving scraped article data.

ACID Properties:
    - Atomicity: All operations in a transaction succeed or all fail
    - Consistency: UNIQUE constraints prevent duplicate data
    - Isolation: Transactions are isolated from each other
    - Durability: Committed data is persisted to disk

Example:
    db = Database()
    db.connect()
    db.create_tables()
    inserted, skipped = db.insert_articles(articles)
    all_data = db.get_all_articles()
    db.close()
"""

import psycopg2
from psycopg2 import extras
from contextlib import contextmanager
from dotenv import dotenv_values
import sys

sys.path.append("../.env")


class Database:
    def __init__(self):
        """
        Initialize database connection.
        Connection string format: postgresql://user:password@host:port/dbname
        Or use environment variable DATABASE_URL
        """
        self.env = dotenv_values(".env")

        self.connection_string = self.env["DATABASE_URL"]

        if not self.connection_string:
            raise ValueError("Database connection string required")
        self.conn = None

    def connect(self):
        """Establish database connection."""
        if self.conn is None or self.conn.closed:
            self.conn = psycopg2.connect(self.connection_string)
            # Disable autocommit for ACID transactions
            self.conn.autocommit = False
        return self.conn

    def close(self):
        """Close database connection."""
        if self.conn and not self.conn.closed:
            self.conn.close()

    @contextmanager
    def transaction(self):
        """
        Context manager for ACID-compliant transactions.
        Automatically commits on success, rollbacks on failure.
        """
        conn = self.connect()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()  # Atomicity: all or nothing
        except Exception as e:
            conn.rollback()  # Rollback on any error
            raise e
        finally:
            cursor.close()

    def create_tables(self):
        """Create the articles table if it doesn't exist."""
        with self.transaction() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS articles (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(500) UNIQUE NOT NULL,
                    instock VARCHAR(50),
                    price VARCHAR(20),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Index for faster lookups on title
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_articles_title
                ON articles(title)
            """)

    def insert_articles(self, articles):
        """
        Insert only missing articles (upsert pattern).
        ACID compliant: all articles insert or none.

        Args:
            articles: List of dicts with 'title', 'instock', 'price'

        Returns:
            Tuple of (inserted_count, skipped_count)
        """
        if not articles:
            return (0, 0)

        inserted = 0
        skipped = 0

        with self.transaction() as cursor:
            for article in articles:
                # Use ON CONFLICT to skip existing titles (Consistency)
                cursor.execute("""
                    INSERT INTO articles (title, instock, price)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (title) DO NOTHING
                    RETURNING id
                """, (article['title'], article['instock'], article['price']))

                if cursor.fetchone():
                    inserted += 1
                else:
                    skipped += 1

        return (inserted, skipped)

    def insert_articles_batch(self, articles):
        """
        Batch insert for better performance on large datasets.
        Still ACID compliant.
        """
        if not articles:
            return (0, 0)

        with self.transaction() as cursor:
            # Get existing titles first
            titles = [a['title'] for a in articles]
            cursor.execute(
                "SELECT title FROM articles WHERE title = ANY(%s)",
                (titles,)
            )
            existing = {row[0] for row in cursor.fetchall()}

            # Filter to only new articles
            new_articles = [a for a in articles if a['title'] not in existing]

            if new_articles:
                # Batch insert using execute_values for performance
                extras.execute_values(
                    cursor,
                    """
                    INSERT INTO articles (title, instock, price)
                    VALUES %s
                    """,
                    [(a['title'], a['instock'], a['price']) for a in new_articles]
                )

            return (len(new_articles), len(existing))

    def get_all_articles(self):
        """Retrieve all articles from database."""
        with self.transaction() as cursor:
            cursor.execute("SELECT id, title, instock, price, created_at FROM articles")
            columns = ['id', 'title', 'instock', 'price', 'created_at']
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def article_exists(self, title):
        """Check if an article with the given title exists."""
        with self.transaction() as cursor:
            cursor.execute("SELECT 1 FROM articles WHERE title = %s", (title,))
            return cursor.fetchone() is not None
