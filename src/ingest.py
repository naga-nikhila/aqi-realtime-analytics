import logging
import os

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

API_KEY = os.getenv("AQI_API_KEY")
BASE_URL = "https://api.waqi.info/feed/{city}/"

CITIES = ["hyderabad", "delhi", "mumbai", "bangalore", "chennai", "kolkata"]


def fetch_city(city):
    """Call the API for one city. Returns the 'data' dict, or None on failure."""
    if not API_KEY:
        raise RuntimeError("AQI_API_KEY not found. Check your .env file.")

    url = BASE_URL.format(city=city)
    try:
        response = requests.get(url, params={"token": API_KEY}, timeout=10)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as error:
        logger.error("Request failed for %s: %s", city, error)
        return None

    if payload.get("status") != "ok":
        logger.error("API returned an error for %s: %s", city, payload.get("data"))
        return None

    return payload["data"]


def parse_reading(city, data):
    """Pull the fields we need out of the raw API response."""
    iaqi = data.get("iaqi", {})

    def value(key):
        return iaqi.get(key, {}).get("v")

    geo = data.get("city", {}).get("geo") or [None, None]

    return {
        "city": city,
        "station": data.get("city", {}).get("name"),
        "latitude": geo[0],
        "longitude": geo[1],
        "recorded_at": data.get("time", {}).get("iso"),
        "aqi": data.get("aqi"),
        "pm25": value("pm25"),
        "pm10": value("pm10"),
        "no2": value("no2"),
        "so2": value("so2"),
        "co": value("co"),
        "o3": value("o3"),
        "temperature": value("t"),
        "humidity": value("h"),
    }