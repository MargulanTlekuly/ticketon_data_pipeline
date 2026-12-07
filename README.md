# Ticketon.kz Data Pipeline Project

**Course:** Data Collection and Preparation  
**Group Members:**
- Bekarys Sayin
- Maksat Sailau
- Margulan Tlek

## Website Description
For our final project, we chose **Ticketon.kz** (https://ticketon.kz). It is a popular website in Kazakhstan for buying tickets to concerts, cinema, theatre, sports, and other events. The website is dynamic and uses JavaScript to load event lists on the page, so we used Playwright to scrape the data properly.

## Project Structure
- `src/scraper.py` - scrapes event data from Ticketon.kz and saves it to `data/raw_data.csv`
- `src/cleaner.py` - cleans the raw data (removes duplicates, handles missing values, fixes text and price types) and saves it to `data/cleaned_data.csv`
- `src/loader.py` - creates the SQLite3 table and loads the cleaned data into `data/output.db`
- `airflow_dag.py` - Apache Airflow DAG that runs the whole pipeline once a day
- `requirements.txt` - list of Python libraries used in the project

## Database Schema
We use SQLite3 (`data/output.db`) and store all cleaned records in the `events` table. Here is the SQL script used to create the table:

```sql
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
```

## How to Run Scraping and Pipeline
1. Create and activate a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate
```

2. Install the required libraries and Playwright browser:
```bash
pip install -r requirements.txt
playwright install chromium
```

3. Run the scripts in order:
```bash
python src/scraper.py
python src/cleaner.py
python src/loader.py
```

## How to Run Airflow
1. Move or copy `airflow_dag.py` and the `src` folder into your Airflow `dags` directory.
2. Start Airflow:
```bash
airflow standalone
```
3. Open `http://localhost:8080` in the browser.
4. Find the DAG called `ticketon_data_pipeline`, turn it on, and click "Trigger DAG".

## Expected Output
After running the pipeline, three files are created in the `data/` folder:
1. `raw_data.csv` - raw data collected directly from the website (around 1280 records).
2. `cleaned_data.csv` - cleaned dataset with no duplicates and formatted columns (718 records, which meets the minimum 200 records requirement).
3. `output.db` - SQLite3 database file with the `events` table containing all 718 cleaned records.