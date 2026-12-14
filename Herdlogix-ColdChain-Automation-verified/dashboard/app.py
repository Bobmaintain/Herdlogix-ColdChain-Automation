from pathlib import Path
import sqlite3
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
DATABASE_PATH = PROJECT_ROOT / "data" / "herdlogix.db"

st.set_page_config(page_title="HerdLogix Cold-Chain", page_icon="🌡️", layout="wide")

# Inject Vercel Web Analytics
st.html("""
<script defer src="https://cdn.vercel-insights.com/v1/script.js"></script>
""")

st.title("🌡️ HerdLogix Cold-Chain Automation")
st.caption("Simulated refrigerated fleet monitoring — educational prototype")

if not DATABASE_PATH.exists():
    st.warning("Database not found. From the project root, run: python -m src.main")
    st.stop()


@st.cache_data(ttl=5)
def load_data(db_path, refresh_token):
    with sqlite3.connect(db_path) as connection:
        return pd.read_sql_query("""
            SELECT s.reading_id, s.truck_id, t.route_name,
                   s.timestamp, s.temperature_c, s.humidity_percent,
                   t.max_safe_temp
            FROM sensor_readings s
            JOIN trucks t ON t.truck_id = s.truck_id
            ORDER BY s.timestamp
        """, connection)


data = load_data(str(DATABASE_PATH), int(DATABASE_PATH.stat().st_mtime))
if data.empty:
    st.info("No readings yet. Run the simulator from the project root.")
    st.stop()

data["timestamp"] = pd.to_datetime(data["timestamp"], errors="coerce", utc=True)
data["temperature_excursion"] = data["temperature_c"] > data["max_safe_temp"]

st.sidebar.header("Filters")
trucks = ["All"] + sorted(data["truck_id"].dropna().unique().tolist())
selected_truck = st.sidebar.selectbox("Truck", trucks)
if selected_truck != "All":
    data = data[data["truck_id"] == selected_truck]

if data.empty:
    st.info("No readings match this filter.")
    st.stop()

latest = data.sort_values("timestamp").groupby("truck_id").tail(1)
excursions = data[data["temperature_excursion"]]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Sensor readings", f"{len(data):,}")
c2.metric("Vehicles monitored", f"{data['truck_id'].nunique()}")
c3.metric("Recorded excursions", f"{len(excursions):,}")
c4.metric("Latest fleet temperature", f"{latest['temperature_c'].mean():.2f} °C")

st.subheader("Latest vehicle conditions")
display_latest = latest[[
    "truck_id", "route_name", "timestamp",
    "temperature_c", "max_safe_temp", "humidity_percent"
]].copy()
display_latest["status"] = latest.apply(
    lambda row: "EXCURSION" if row["temperature_excursion"] else "NORMAL",
    axis=1
)
st.dataframe(display_latest, use_container_width=True, hide_index=True)

st.subheader("Temperature over time")
fig_temp = px.line(
    data, x="timestamp", y="temperature_c", color="truck_id",
    markers=True, hover_data=["route_name", "max_safe_temp"]
)
# Plot each truck's own configured limit instead of assuming a global threshold.
for truck_id, truck_data in data.groupby("truck_id"):
    truck_data = truck_data.sort_values("timestamp")
    fig_temp.add_scatter(
        x=truck_data["timestamp"],
        y=truck_data["max_safe_temp"],
        mode="lines",
        name=f"{truck_id} safe limit",
        line={"dash": "dash"},
        hovertemplate="%{y:.2f} °C<extra>Configured limit</extra>",
    )
st.plotly_chart(fig_temp, use_container_width=True)

st.subheader("Humidity over time")
fig_humidity = px.line(
    data, x="timestamp", y="humidity_percent", color="truck_id", markers=True
)
st.plotly_chart(fig_humidity, use_container_width=True)

st.subheader("Fleet summary")
summary = data.groupby(["truck_id", "route_name"]).agg(
    readings=("reading_id", "count"),
    mean_temperature=("temperature_c", "mean"),
    maximum_temperature=("temperature_c", "max"),
    excursions=("temperature_excursion", "sum"),
).reset_index().round(2)
st.dataframe(summary, use_container_width=True, hide_index=True)

st.subheader("Temperature excursion records")
if excursions.empty:
    st.success("No above-limit readings in the selected data.")
else:
    st.dataframe(
        excursions[[
            "truck_id", "route_name", "timestamp",
            "temperature_c", "max_safe_temp"
        ]],
        use_container_width=True,
        hide_index=True,
    )

st.subheader("Excursion episodes and vehicle risk")
from src.monitoring.excursion import ExcursionAnalyzer
from src.monitoring.risk_engine import VehicleRiskEngine
from src.prediction.temperature_forecast import TemperatureForecastEngine

excursion_report = ExcursionAnalyzer().analyse(data)
if excursion_report.empty:
    st.write("No excursion episodes identified.")
else:
    st.dataframe(excursion_report, use_container_width=True, hide_index=True)

risk_report = VehicleRiskEngine().classify(data)
if not risk_report.empty:
    st.dataframe(risk_report, use_container_width=True, hide_index=True)

st.subheader("Five-minute temperature trend projection")
forecast = TemperatureForecastEngine().forecast(data)
if forecast.empty:
    st.info("At least three readings at distinct times per truck are needed.")
else:
    st.dataframe(forecast, use_container_width=True, hide_index=True)

st.subheader("Download data")
csv = data.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered sensor readings (CSV)",
    data=csv,
    file_name="herdlogix_filtered_readings.csv",
    mime="text/csv",
)

with st.expander("Raw sensor dataset"):
    st.dataframe(data, use_container_width=True, hide_index=True)

st.caption(
    "Forecasts and risk categories are illustrative analytical outputs, "
    "not validated food-safety decisions."
)
