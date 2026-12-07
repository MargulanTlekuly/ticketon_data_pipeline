import os
import re
import logging
import pandas as pd
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def extract_price(text):
    if not isinstance(text, str):
        return 0
    matches = re.findall(r'(\d[\d\s]*)\s*(?:тг|₸|тенге)', text.lower())
    if matches:
        clean_num = re.sub(r'\s+', '', matches[0])
        if clean_num.isdigit():
            return int(clean_num)
    return 0

def clean_data():
    input_path = "data/raw_data.csv"
    output_path = "data/cleaned_data.csv"
    
    if not os.path.exists(input_path):
        logging.error(f"Input file not found: {input_path}")
        raise FileNotFoundError(f"{input_path} does not exist.")
        
    logging.info("Starting data cleaning and preprocessing...")
    df = pd.read_csv(input_path)
    initial_count = len(df)
    logging.info(f"Loaded {initial_count} raw records.")
    
    df['title'] = df['title'].fillna('Unknown Title').astype(str)
    df['category'] = df['category'].fillna('General').astype(str)
    df['city'] = df['city'].fillna('Unknown City').astype(str)
    df['raw_details'] = df['raw_details'].fillna('No Details').astype(str)
    df['url'] = df['url'].fillna('').astype(str)
    
    df = df[df['url'] != '']
    
    df['title'] = df['title'].apply(lambda x: re.sub(r'\s+', ' ', x).strip())
    df['raw_details'] = df['raw_details'].apply(lambda x: re.sub(r'\s+', ' ', x).strip())
    df['city'] = df['city'].str.strip().str.title()
    df['category'] = df['category'].str.strip().str.title()
    
    invalid_titles = ['Unknown Title', 'Купить билет', 'Билеты', 'Подробнее', 'Все события', 'Показать еще', '']
    df = df[~df['title'].isin(invalid_titles)]
    df = df[~df['title'].str.match(r'^\d+\+$')]
    df = df[df['title'].str.len() > 2]
    
    df['info_len'] = df['title'].str.len() + df['raw_details'].str.len()
    df = df.sort_values(by='info_len', ascending=False)
    
    df = df.drop_duplicates(subset=['url', 'city'], keep='first')
    df = df.drop(columns=['info_len'])
    
    df['price_kzt'] = df['raw_details'].apply(extract_price)
    df['price_kzt'] = pd.to_numeric(df['price_kzt'], errors='coerce').fillna(0).astype(int)
    
    df['event_slug'] = df['url'].apply(lambda x: x.rstrip('/').split('/')[-1].split('?')[0])
    df['scraped_date'] = datetime.now().strftime("%Y-%m-%d")
    
    columns_order = ['event_slug', 'title', 'category', 'city', 'price_kzt', 'raw_details', 'url', 'scraped_date']
    df = df[columns_order]
    
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    final_count = len(df)
    
    logging.info(f"Removed {initial_count - final_count} duplicate or invalid records.")
    logging.info(f"Cleaning completed successfully. Final dataset size: {final_count} records.")
    logging.info(f"Cleaned data saved to: {output_path}")

if __name__ == "__main__":
    clean_data()