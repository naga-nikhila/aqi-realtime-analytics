import logging
import os
import sqlite3
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "aqi.db"
SCHEMA_SQLITE = ROOT / "sql" / "schema.sql"
SCHEMA_POSTGRES = ROOT / "sql" / "schema_postgres.sql"


def using_cloud():
    return bool(os.getenv("DATABASE_URL"))


def get_connection():
    if using_cloud():
        import psycopg
        return psycopg.connect(os.getenv("DATABASE_URL"))
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the tables if they don't exist yet."""
    if using_cloud():
        with get_connection() as conn:
            conn.execute(SCHEMA_POSTGRES.read_text(encoding="utf-8"))
    else:
        with get_connection() as conn:
            conn.executescript(SCHEMA_SQLITE.read_text(encoding="utf-8"))


def save_reading(conn, reading):
    """Insert one cleaned reading. Returns True if it was new."""
    if using_cloud():
        return _save_postgres(conn, reading)
    return _save_sqlite(conn, reading)


def _save_postgres(conn, reading):
    conn.execute(
        """INSERT INTO cities (city_name, station, latitude, longitude)
           VALUES (%s, %s, %s, %s)
           ON CONFLICT (city_name) DO NOTHING""",
        (reading["city"], reading["station"], reading["latitude"], reading["longitude"]),
    )
    city_id = conn.execute(
        "SELECT city_id FROM cities WHERE city_name = %s", (reading["city"],)
    ).fetchone()[0]

    recorded_at = datetime.fromisoformat(reading["recorded_at"])
    cursor = conn.execute(
        """INSERT INTO readings
           (city_id, recorded_at, aqi, pm25, pm10, no2, so2, co, o3, temperature, humidity)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
           ON CONFLICT (city_id, recorded_at) DO NOTHING""",
        (
            city_id, recorded_at, reading["aqi"],
            reading["pm25"], reading["pm10"], reading["no2"],
            reading["so2"], reading["co"], reading["o3"],
            reading["temperature"], reading["humidity"],
        ),
    )
    return cursor.rowcount == 1


def _save_sqlite(conn, reading):
    conn.execute(
        """INSERT OR IGNORE INTO cities (city_name, station, latitude, longitude)
           VALUES (?, ?, ?, ?)""",
        (reading["city"], reading["station"], reading["latitude"], reading["longitude"]),
    )
    city_id = conn.execute(
        "SELECT city_id FROM cities WHERE city_name = ?", (reading["city"],)
    ).fetchone()[0]

    cursor = conn.execute(
        """INSERT OR IGNORE INTO readings
           (city_id, recorded_at, aqi, pm25, pm10, no2, so2, co, o3, temperature, humidity)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            city_id, reading["recorded_at"], reading["aqi"],
            reading["pm25"], reading["pm10"], reading["no2"],
            reading["so2"], reading["co"], reading["o3"],
            reading["temperature"], reading["humidity"],
        ),
    )
    return cursor.rowcount == 1