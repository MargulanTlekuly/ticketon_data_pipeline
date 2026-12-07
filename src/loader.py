import os
import sqlite3
import logging
import pandas as pd

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_schema(conn):
    create_table_query = """
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_slug TEXT NOT NULL,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        city TEXT NOT NULL,
        price_kzt INTEGER DEFAULT 0,
        raw_details TEXT,
        url TEXT NOT NULL,
        scraped_date TEXT NOT NULL,
        UNIQUE(url, city)
    );
    """
    cursor = conn.cursor()
    cursor.execute(create_table_query)
    conn.commit()
    logging.info("Database table schema 'events' verified/created successfully.")

def load_to_db():
    input_path = "data/cleaned_data.csv"
    db_path = "data/output.db"
    
    if not os.path.exists(input_path):
        logging.error(f"Cleaned data file not found: {input_path}")
        raise FileNotFoundError(f"{input_path} does not exist.")
        
    logging.info("Starting data loading process into SQLite3...")
    df = pd.read_csv(input_path)
    
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(db_path)
    
    create_schema(conn)
    
    cursor = conn.cursor()
    cursor.execute("DELETE FROM events;")
    conn.commit()
    
    records = df.to_dict(orient='records')
    insert_query = """
    INSERT OR IGNORE INTO events (event_slug, title, category, city, price_kzt, raw_details, url, scraped_date)
    VALUES (:event_slug, :title, :category, :city, :price_kzt, :raw_details, :url, :scraped_date);
    """
    
    cursor.executemany(insert_query, records)
    conn.commit()
    
    cursor.execute("SELECT COUNT(*) FROM events;")
    total_in_db = cursor.fetchone()[0]
    
    conn.close()
    
    logging.info(f"Successfully loaded {total_in_db} records into SQLite database: {db_path}")

if __name__ == "__main__":
    load_to_db()