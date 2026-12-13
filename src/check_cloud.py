import os

import psycopg
from dotenv import load_dotenv

load_dotenv()
url = os.getenv("DATABASE_URL")

if not url:
    raise SystemExit("DATABASE_URL not found in .env")

with psycopg.connect(url) as conn:
    version = conn.execute("SELECT version()").fetchone()[0]
    print("Connected to:", version[:50])
    try:
        count = conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
        print("Readings in cloud database:", count)
    except psycopg.errors.UndefinedTable:
        print("Tables not created yet. Run: python -m src.main")