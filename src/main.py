import logging

from src.clean import clean_reading
from src.db import get_connection, init_db, save_reading
from src.ingest import CITIES, fetch_city, parse_reading

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


def run():
    init_db()
    saved = 0

    with get_connection() as conn:
        for city in CITIES:
            data = fetch_city(city)
            if data is None:
                continue

            reading = clean_reading(parse_reading(city, data))
            if reading is None:
                continue

            if save_reading(conn, reading):
                saved += 1
                logger.info("Saved %s: AQI %s", city, reading["aqi"])
            else:
                logger.info("Already stored: %s (%s)", city, reading["recorded_at"])

    logger.info("Done. %d new readings saved.", saved)


if __name__ == "__main__":
    run()