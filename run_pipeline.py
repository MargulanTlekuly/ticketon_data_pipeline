import os
import logging
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("logs", exist_ok=True)
os.makedirs("data/charts", exist_ok=True)

log_file = "logs/pipeline_execution.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, mode='w', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

from src.scraper import scrape_ticketon
from src.cleaner import clean_data
from src.loader import load_to_db

def generate_charts():
    logging.info("Generating summary charts for the project report...")
    df = pd.read_csv("data/cleaned_data.csv")
    
    plt.figure(figsize=(8, 5))
    df['city'].value_counts().plot(kind='bar', color='steelblue')
    plt.title('Number of Events by City (Ticketon.kz)')
    plt.xlabel('City')
    plt.ylabel('Event Count')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('data/charts/events_by_city.png')
    plt.close()

    plt.figure(figsize=(8, 5))
    df['category'].value_counts().plot(kind='bar', color='darkorange')
    plt.title('Number of Events by Category (Ticketon.kz)')
    plt.xlabel('Category')
    plt.ylabel('Event Count')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('data/charts/events_by_category.png')
    plt.close()
    
    logging.info("Charts saved successfully in data/charts/ directory.")

if __name__ == "__main__":
    logging.info("=== STARTING TICKETON ETL PIPELINE (DAG: ticketon_data_pipeline) ===")
    logging.info("--- Task 1: scrape_ticketon_events ---")
    scrape_ticketon()
    logging.info("--- Task 2: clean_and_preprocess_events ---")
    clean_data()
    logging.info("--- Task 3: load_events_to_sqlite ---")
    load_to_db()
    generate_charts()
    logging.info("=== PIPELINE EXECUTION COMPLETED SUCCESSFULLY ===")