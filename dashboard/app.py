import os
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

SQLITE_PATH = Path(__file__).resolve().parent.parent / "data" / "aqi.db"

QUERY = """SELECT c.city_name, r.recorded_at, r.aqi, r.pm25, r.pm10
           FROM readings r JOIN cities c ON c.city_id = r.city_id
           ORDER BY r.recorded_at"""
COLUMNS = ["city_name", "recorded_at", "aqi", "pm25", "pm10"]

st.set_page_config(page_title="India AQI Monitor", layout="wide")


def get_database_url():
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    try:
        return st.secrets["DATABASE_URL"]
    except Exception:
        return None


def aqi_category(aqi):
    if aqi <= 50:
        return "Good"
    if aqi <= 100:
        return "Moderate"
    if aqi <= 150:
        return "Unhealthy for sensitive groups"
    if aqi <= 200:
        return "Unhealthy"
    if aqi <= 300:
        return "Very unhealthy"
    return "Hazardous"


@st.cache_data(ttl=300)
def load_data():
    url = get_database_url()
    if url:
        import psycopg

        with psycopg.connect(url) as conn:
            rows = conn.execute(QUERY).fetchall()
    else:
        conn = sqlite3.connect(SQLITE_PATH)
        rows = conn.execute(QUERY).fetchall()
        conn.close()

    df = pd.DataFrame(rows, columns=COLUMNS)
    if df.empty:
        return df
    df["recorded_at"] = pd.to_datetime(df["recorded_at"], utc=True).dt.tz_convert("Asia/Kolkata")
    df["city_name"] = df["city_name"].str.title()
    return df


st.title("Real-Time Air Quality Monitor - India")

df = load_data()
if df.empty:
    st.warning("No data yet. Run the pipeline first: python -m src.main")
    st.stop()

# Latest reading per city
latest = df.sort_values("recorded_at").groupby("city_name").tail(1).sort_values("aqi", ascending=False)

st.subheader("Latest AQI by city")
cols = st.columns(len(latest))
for col, (_, row) in zip(cols, latest.iterrows()):
    col.metric(row["city_name"], int(row["aqi"]))
    col.caption(aqi_category(row["aqi"]))

fig_bar = px.bar(latest, x="city_name", y="aqi", color="aqi",
                 color_continuous_scale="RdYlGn_r", labels={"city_name": "City", "aqi": "AQI"})
st.plotly_chart(fig_bar, width="stretch")

# Trend for chosen cities
st.subheader("AQI over time")
cities = sorted(df["city_name"].unique())
chosen = st.multiselect("Choose cities", cities, default=cities)
trend = df[df["city_name"].isin(chosen)]
fig_line = px.line(trend, x="recorded_at", y="aqi", color="city_name", markers=True,
                   labels={"recorded_at": "Time (IST)", "aqi": "AQI", "city_name": "City"})
st.plotly_chart(fig_line, width="stretch")

source = "cloud database" if get_database_url() else "local database"
st.caption(
    f"Total readings stored: {len(df)} | Source: {source} | "
    f"Latest reading: {df['recorded_at'].max():%Y-%m-%d %H:%M} IST"
)