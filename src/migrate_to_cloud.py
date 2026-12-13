import sqlite3

from src.db import DB_PATH, _save_postgres, get_connection, init_db, using_cloud


def main():
    if not using_cloud():
        raise SystemExit("DATABASE_URL not found in .env")
    if not DB_PATH.exists():
        raise SystemExit("No local database found at data/aqi.db")

    local = sqlite3.connect(DB_PATH)
    local.row_factory = sqlite3.Row
    rows = local.execute(
        """SELECT c.city_name AS city, c.station, c.latitude, c.longitude,
                  r.recorded_at, r.aqi, r.pm25, r.pm10, r.no2, r.so2, r.co, r.o3,
                  r.temperature, r.humidity
           FROM readings r JOIN cities c ON c.city_id = r.city_id
           ORDER BY r.recorded_at"""
    ).fetchall()
    local.close()

    init_db()
    copied = 0
    with get_connection() as cloud:
        for row in rows:
            if _save_postgres(cloud, dict(row)):
                copied += 1

    print(f"Local rows: {len(rows)} | newly copied to cloud: {copied}")


if __name__ == "__main__":
    main()