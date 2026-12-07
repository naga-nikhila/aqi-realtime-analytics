CREATE TABLE IF NOT EXISTS cities (
    city_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    city_name   TEXT UNIQUE NOT NULL,
    station     TEXT,
    latitude    REAL,
    longitude   REAL
);

CREATE TABLE IF NOT EXISTS readings (
    reading_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id      INTEGER NOT NULL REFERENCES cities(city_id),
    recorded_at  TEXT NOT NULL,
    aqi          INTEGER,
    pm25         REAL,
    pm10         REAL,
    no2          REAL,
    so2          REAL,
    co           REAL,
    o3           REAL,
    temperature  REAL,
    humidity     REAL,
    UNIQUE (city_id, recorded_at)
);

CREATE INDEX IF NOT EXISTS idx_readings_city_time
    ON readings (city_id, recorded_at);