-- this script is auto
-- connected with $POSTGRES_DB and with the user $POSTGRES_USER.

CREATE EXTENSION IF NOT EXISTS pg_trgm;  
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";  

-- creates tables 
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    instock BOOLEAN,
    price FLOAT(24),
    source VARCHAR(50) DEFAULT 'openlibrary',
    date_of_scraping DATE DEFAULT CURRENT_DATE,
);

-- -- Index for faster research
CREATE INDEX idx_livres_titre ON books(title);