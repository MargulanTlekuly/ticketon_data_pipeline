import os
import re
import time
import logging
import pandas as pd
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def scrape_ticketon():
    logging.info("Starting data extraction from Ticketon.kz...")
    
    urls_to_scrape = [
        ("https://ticketon.kz/concerts", "Concerts", "Kazakhstan"),
        ("https://ticketon.kz/concerts?page=2", "Concerts", "Kazakhstan"),
        ("https://ticketon.kz/concerts?page=3", "Concerts", "Kazakhstan"),
        ("https://ticketon.kz/concerts?page=4", "Concerts", "Kazakhstan"),
        ("https://ticketon.kz/almaty", "Featured", "Almaty"),
        ("https://ticketon.kz/almaty/concerts", "Concerts", "Almaty"),
        ("https://ticketon.kz/almaty/concerts?page=2", "Concerts", "Almaty"),
        ("https://ticketon.kz/almaty/concerts?page=3", "Concerts", "Almaty"),
        ("https://ticketon.kz/almaty/theatres", "Theatre", "Almaty"),
        ("https://ticketon.kz/almaty/theatres?page=2", "Theatre", "Almaty"),
        ("https://ticketon.kz/almaty/theatres?page=3", "Theatre", "Almaty"),
        ("https://ticketon.kz/almaty/sports", "Sports", "Almaty"),
        ("https://ticketon.kz/almaty/cinema", "Cinema", "Almaty"),
        ("https://ticketon.kz/almaty/children", "Children", "Almaty"),
        ("https://ticketon.kz/almaty/tours", "Tours", "Almaty"),
        ("https://ticketon.kz/astana", "Featured", "Astana"),
        ("https://ticketon.kz/astana/concerts", "Concerts", "Astana"),
        ("https://ticketon.kz/astana/concerts?page=2", "Concerts", "Astana"),
        ("https://ticketon.kz/astana/theatres", "Theatre", "Astana"),
        ("https://ticketon.kz/astana/theatres?page=2", "Theatre", "Astana"),
        ("https://ticketon.kz/astana/sports", "Sports", "Astana"),
        ("https://ticketon.kz/astana/cinema", "Cinema", "Astana"),
        ("https://ticketon.kz/astana/children", "Children", "Astana"),
        ("https://ticketon.kz/shymkent", "Featured", "Shymkent"),
        ("https://ticketon.kz/shymkent/cinema", "Cinema", "Shymkent"),
        ("https://ticketon.kz/shymkent/concerts", "Concerts", "Shymkent"),
        ("https://ticketon.kz/shymkent/theatres", "Theatre", "Shymkent"),
        ("https://ticketon.kz/karaganda", "Featured", "Karaganda"),
        ("https://ticketon.kz/karaganda/concerts", "Concerts", "Karaganda"),
        ("https://ticketon.kz/karaganda/theatres", "Theatre", "Karaganda"),
        ("https://ticketon.kz/aktobe", "Featured", "Aktobe"),
        ("https://ticketon.kz/atyrau", "Featured", "Atyrau"),
        ("https://ticketon.kz/pavlodar", "Featured", "Pavlodar"),
        ("https://ticketon.kz/aktau", "Featured", "Aktau"),
        ("https://ticketon.kz/oskemen", "Featured", "Oskemen")
    ]
    
    all_events = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]
        )
        page = browser.new_page()
        
        for url, category, city in urls_to_scrape:
            logging.info(f"Scraping: {city} - {category} ({url})")
            try:
                page.goto(url, timeout=60000)
                page.wait_for_timeout(1500)
                
                for _ in range(2):
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    time.sleep(0.8)
                
                html_content = page.content()
                soup = BeautifulSoup(html_content, 'html.parser')
                
                links = soup.find_all('a', href=True)
                
                for link in links:
                    href = link['href']
                    if any(k in href for k in ['/event/', '/show/', '/cinema/', '/sport/']):
                        full_url = "https://ticketon.kz" + href if href.startswith('/') else href
                        raw_text = link.get_text(separator=" | ", strip=True)
                        
                        parts = [p.strip() for p in raw_text.split("|") if p.strip()]
                        valid_parts = [p for p in parts if not re.match(r'^\d+\+$', p) and len(p) > 2]
                        
                        if not valid_parts:
                            continue
                            
                        title = valid_parts[0]
                        details = " , ".join(valid_parts[1:]) if len(valid_parts) > 1 else "No Details"
                        
                        all_events.append({
                            "title": title,
                            "category": category,
                            "city": city,
                            "raw_details": details,
                            "url": full_url
                        })
                        
            except Exception as e:
                logging.error(f"Error scraping {url}: {e}")
                
        browser.close()

    os.makedirs("data", exist_ok=True)
    df = pd.DataFrame(all_events)
    output_path = "data/raw_data.csv"
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    
    logging.info(f"Scraping completed successfully. Total raw records collected: {len(df)}")
    logging.info(f"Data saved to: {output_path}")

if __name__ == "__main__":
    scrape_ticketon()