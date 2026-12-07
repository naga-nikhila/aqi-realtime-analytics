import logging
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "aqi.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the tables if they don't exist yet."""
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def save_reading(conn, reading):
    """Insert one cleaned reading. Returns True if it was new."""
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