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
- `airflow_dag.py` - Apache Airflow DAG that runs the whole pipeline once every 24 hours
- `docker-compose.yml` - Docker configuration to run Apache Airflow with Playwright and Pandas
- `run_pipeline.py` - local script to run the full pipeline and generate summary charts in `data/charts/`
- `logs/` - stores pipeline execution logs (`pipeline_execution.log`)
- `report/` - contains the final project report (`final_project_report.pdf`)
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

## How to Run Scraping and Pipeline Locally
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
*(Or run the entire pipeline and generate charts with one command: `python run_pipeline.py`)*

## How to Run Apache Airflow (via Docker)
1. Make sure Docker Desktop is running on your computer.
2. Start the Airflow container from the project folder:
```bash
docker compose up
```
3. Open `http://localhost:8080` in the browser and log in (`username: admin`, `password: admin`).
4. Find the DAG called `ticketon_data_pipeline`, unpause it, and click "Trigger DAG".

## Expected Output
After running the pipeline, the following files are created in the `data/` folder:
1. `raw_data.csv` - raw data collected directly from the website (1,283 records).
2. `cleaned_data.csv` - cleaned dataset with no duplicates and formatted columns (723 records, which exceeds the minimum 200 records requirement).
3. `output.db` - SQLite3 database file with the `events` table containing all 723 cleaned records.
4. `charts/` - summary bar charts (`events_by_city.png` and `events_by_category.png`).