import logging

logger = logging.getLogger(__name__)

NUMERIC_FIELDS = ["aqi", "pm25", "pm10", "no2", "so2", "co", "o3"]


def to_number(value):
    """Convert to float, or None if it isn't a valid number."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def clean_reading(reading):
    """Validate one reading. Returns a cleaned dict, or None if unusable."""
    if not reading.get("recorded_at"):
        logger.warning("Skipping %s: no timestamp", reading.get("city"))
        return None

    cleaned = dict(reading)

    for field in NUMERIC_FIELDS + ["temperature", "humidity"]:
        cleaned[field] = to_number(reading.get(field))

    # AQI is the key value, so a reading without it is useless
    if cleaned["aqi"] is None or not (0 <= cleaned["aqi"] <= 1000):
        logger.warning("Skipping %s: invalid AQI %r", reading.get("city"), reading.get("aqi"))
        return None

    # Pollutant concentrations can't be negative
    for field in ["pm25", "pm10", "no2", "so2", "co", "o3"]:
        if cleaned[field] is not None and cleaned[field] < 0:
            cleaned[field] = None

    cleaned["aqi"] = int(cleaned["aqi"])
    return cleaned