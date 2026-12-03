import sqlite3
from pathlib import Path
from datetime import datetime, date, time, timedelta

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

# The database is expected to be in the same folder as this app.py file.
DB_PATH = Path(__file__).resolve().parent / "sensor_data.db"

st.set_page_config(page_title="BME280 Sensor Dashboard", page_icon="🌡️", layout="wide")
st.title("🌡️ Raspberry Pi – BME280 Sensor Dashboard")
st.caption("Live temperature, humidity and pressure readings from the SQLite database.")


def read_measurements(start_dt=None, end_dt=None):
    """Read measurements using a short-lived SQLite connection."""
    if not DB_PATH.exists():
        return pd.DataFrame()

    query = """
        SELECT timestamp, temperature, humidity, pressure
        FROM measurements
    """
    params = []

    if start_dt is not None and end_dt is not None:
        query += " WHERE timestamp >= ? AND timestamp <= ?"
        params = [start_dt.strftime("%Y-%m-%d %H:%M:%S"),
                  end_dt.strftime("%Y-%m-%d %H:%M:%S")]

    query += " ORDER BY timestamp ASC"

    # Open and close a connection for each refresh. This works alongside
    # the MQTT script, which is writing new rows to the same SQLite database.
    with sqlite3.connect(DB_PATH, timeout=10) as connection:
        df = pd.read_sql_query(query, connection, params=params)

    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        for column in ["temperature", "humidity", "pressure"]:
            df[column] = pd.to_numeric(df[column], errors="coerce")
        df = df.dropna(subset=["timestamp"])

    return df


if not DB_PATH.exists():
    st.error(f"Database not found: {DB_PATH}")
    st.info("Put app.py in the same folder as sensor_data.db, or update DB_PATH in this file.")
    st.stop()

# Time-frame controls
with st.sidebar:
    st.header("Display settings")
    period = st.selectbox(
        "Choose time frame",
        ["Last 15 minutes", "Last hour", "Last 6 hours", "Last 24 hours",
         "Last 7 days", "Last 30 days", "All data", "Custom dates"]
    )

    now = datetime.now()
    if period == "Last 15 minutes":
        start_dt, end_dt = now - timedelta(minutes=15), now
    elif period == "Last hour":
        start_dt, end_dt = now - timedelta(hours=1), now
    elif period == "Last 6 hours":
        start_dt, end_dt = now - timedelta(hours=6), now
    elif period == "Last 24 hours":
        start_dt, end_dt = now - timedelta(hours=24), now
    elif period == "Last 7 days":
        start_dt, end_dt = now - timedelta(days=7), now
    elif period == "Last 30 days":
        start_dt, end_dt = now - timedelta(days=30), now
    elif period == "Custom dates":
        date_range = st.date_input(
            "Select date range",
            value=(date.today() - timedelta(days=1), date.today())
        )
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_dt = datetime.combine(date_range[0], time.min)
            end_dt = datetime.combine(date_range[1], time.max)
        else:
            st.warning("Select both a start date and an end date.")
            st.stop()
    else:
        start_dt, end_dt = None, None

    st.caption("Dashboard refreshes automatically every 5 seconds.")

# Streamlit fragment refreshes the dashboard without rerunning the whole app.
@st.fragment(run_every="5s")
def dashboard():
    df = read_measurements(start_dt, end_dt)

    if df.empty:
        st.warning("No measurements found for this time frame.")
        st.write("Check that the MQTT collector is running and saving data to sensor_data.db.")
        return

    latest = df.iloc[-1]
    latest_time = latest["timestamp"]

    st.caption(f"Latest reading: {latest_time.strftime('%Y-%m-%d %H:%M:%S')}")

    # Three gauge charts
    c1, c2, c3 = st.columns(3)

    gauge_specs = [
        (c1, "Temperature", latest["temperature"], "°C", -10, 50),
        (c2, "Humidity", latest["humidity"], "%", 0, 100),
        (c3, "Pressure", latest["pressure"], "hPa", 900, 1100),
    ]

    for column, title, value, units, minimum, maximum in gauge_specs:
        with column:
            if pd.isna(value):
                st.metric(title, "No reading")
                continue
            gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=float(value),
                number={"suffix": f" {units}"},
                title={"text": title},
                gauge={
                    "axis": {"range": [minimum, maximum]},
                    "bar": {"color": "#2878B5"},
                    "steps": [
                        {"range": [minimum, minimum + (maximum-minimum)*0.5],
                         "color": "#E8F1F8"},
                        {"range": [minimum + (maximum-minimum)*0.5, maximum],
                         "color": "#F4F7FA"},
                    ],
                },
            ))
            gauge.update_layout(height=250, margin=dict(l=20, r=20, t=55, b=10))
            st.plotly_chart(gauge, use_container_width=True)

    st.subheader("Measurements over time")
    metric = st.selectbox(
        "Graph to display",
        ["All measurements", "Temperature", "Humidity", "Pressure"],
        key="graph_metric"
    )

    labels = {
        "temperature": ("Temperature", "°C"),
        "humidity": ("Humidity", "%"),
        "pressure": ("Pressure", "hPa"),
    }

    if metric == "All measurements":
        # Separate charts avoid misleading comparisons between different units.
        for column, (label, unit) in labels.items():
            fig = px.line(
                df, x="timestamp", y=column,
                title=f"{label} ({unit})",
                labels={"timestamp": "Time", column: f"{label} ({unit})"}
            )
            fig.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig, use_container_width=True)
    else:
        column = metric.lower()
        label, unit = labels[column]
        fig = px.line(
            df, x="timestamp", y=column,
            title=f"{label} ({unit})",
            labels={"timestamp": "Time", column: f"{label} ({unit})"}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("Show measurement data"):
        st.dataframe(df.sort_values("timestamp", ascending=False),
                     use_container_width=True, hide_index=True)

    st.caption(f"Showing {len(df)} measurement(s). Database: {DB_PATH.name}")


dashboard()
