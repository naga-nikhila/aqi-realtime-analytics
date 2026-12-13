CREATE TABLE IF NOT EXISTS cities (
    city_id     SERIAL PRIMARY KEY,
    city_name   TEXT UNIQUE NOT NULL,
    station     TEXT,
    latitude    DOUBLE PRECISION,
    longitude   DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS readings (
    reading_id   SERIAL PRIMARY KEY,
    city_id      INTEGER NOT NULL REFERENCES cities(city_id),
    recorded_at  TIMESTAMPTZ NOT NULL,
    aqi          INTEGER,
    pm25         DOUBLE PRECISION,
    pm10         DOUBLE PRECISION,
    no2          DOUBLE PRECISION,
    so2          DOUBLE PRECISION,
    co           DOUBLE PRECISION,
    o3           DOUBLE PRECISION,
    temperature  DOUBLE PRECISION,
    humidity     DOUBLE PRECISION,
    UNIQUE (city_id, recorded_at)
);

CREATE INDEX IF NOT EXISTS idx_readings_city_time
    ON readings (city_id, recorded_at);