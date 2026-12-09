# Real-Time Air Quality Analytics Platform

![Dashboard screenshot](docs/dashboard.png)

A data pipeline that collects live air-quality (AQI) data for Indian cities, stores it in a SQL database, and analyses it with SQL. A dashboard and forecasting model are being added.

## What it does
- Fetches live AQI and pollutant data (PM2.5, PM10, NO2, SO2, CO, O3) from the WAQI API
- Cleans and validates every reading
- Stores the data in a normalised SQLite database (no duplicate readings)
- Runs automatically every hour
- Includes SQL queries for rankings, trends and moving averages

## Tech stack
Python, SQL (SQLite), pandas, requests, Git and GitHub

## Project structure
```
src/ingest.py      fetches data from the API
src/clean.py       validates and cleans readings
src/db.py          creates the database and saves readings
src/main.py        runs the whole pipeline
src/run_sql.py     runs the analytics queries
sql/schema.sql     table definitions
sql/analytics.sql  analysis queries
```

## How to run
1. Clone the repo and create a virtual environment
2. Install the libraries: `pip install -r requirements.txt`
3. Get a free token from https://aqicn.org/data-platform/token
4. Create a `.env` file containing `AQI_API_KEY=your_token`
5. Run the pipeline: `python -m src.main`
6. Run the analysis: `python -m src.run_sql`

## Roadmap
- [x] Data collection, cleaning and storage
- [x] Hourly automation
- [ ] SQL analytics
- [ ] Cloud database
- [ ] Streamlit dashboard
- [ ] 24-hour AQI forecasting
- [ ] Natural-language query assistant