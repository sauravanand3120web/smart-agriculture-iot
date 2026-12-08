import time
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Smart Agriculture IoT", page_icon="🌱", layout="wide")

st.title("🌱 Smart Agriculture & Automated Irrigation")
st.caption("Software-based IoT prototype • Simulated sensors • Automated irrigation decisions")

st.info(
    "Demo note: Sensor readings are simulated in software. No physical sensors, pump, "
    "Arduino, or ESP32 are connected."
)

# -------------------- Sidebar controls --------------------
st.sidebar.header("⚙️ Farm simulation")
zone_count = st.sidebar.slider("Number of farm zones", 2, 8, 4)
moisture_threshold = st.sidebar.slider("Irrigation trigger: soil moisture (%)", 10, 60, 30)
temperature_limit = st.sidebar.slider("High temperature alert (°C)", 25, 50, 38)
auto_mode = st.sidebar.toggle("Enable automatic irrigation", value=True)
refresh_seconds = st.sidebar.slider("Simulation refresh interval (seconds)", 2, 10, 4)

if "history" not in st.session_state:
    st.session_state.history = []
if "last_update" not in st.session_state:
    st.session_state.last_update = datetime.now()
if "pump_states" not in st.session_state:
    st.session_state.pump_states = {}

# -------------------- Sensor simulation --------------------
def generate_readings(n_zones: int) -> pd.DataFrame:
    rows = []
    now = datetime.now()
    for i in range(1, n_zones + 1):
        zone = f"Zone {i}"
        # Stable but changing values; each zone has a slightly different moisture profile.
        moisture = float(np.clip(np.random.normal(36 - (i % 3) * 7, 8), 8, 75))
        temperature = float(np.clip(np.random.normal(31 + (i % 3) * 2, 3), 18, 48))
        humidity = float(np.clip(np.random.normal(58 - (i % 2) * 8, 9), 20, 95))
        rainfall = float(np.clip(np.random.normal(1.5, 1.8), 0, 12))
        rows.append({
            "timestamp": now,
            "zone": zone,
            "soil_moisture": round(moisture, 1),
            "temperature": round(temperature, 1),
            "humidity": round(humidity, 1),
            "rainfall": round(rainfall, 1),
        })
    return pd.DataFrame(rows)

def irrigation_decision(row):
    if row["rainfall"] >= 4:
        return "Paused — rainfall detected"
    if row["soil_moisture"] < moisture_threshold:
        return "Irrigation ON" if auto_mode else "Needs irrigation"
    return "Irrigation OFF"

current = generate_readings(zone_count)
current["irrigation_status"] = current.apply(irrigation_decision, axis=1)
current["health"] = np.where(
    (current["soil_moisture"] < moisture_threshold) |
    (current["temperature"] > temperature_limit),
    "Attention", "Healthy"
)

# Keep a rolling history of simulated readings.
st.session_state.history.extend(current.to_dict("records"))
history_df = pd.DataFrame(st.session_state.history)
if not history_df.empty:
    cutoff = datetime.now() - timedelta(hours=2)
    history_df = history_df[history_df["timestamp"] >= cutoff]
    st.session_state.history = history_df.to_dict("records")

# -------------------- Summary metrics --------------------
avg_moisture = current["soil_moisture"].mean()
avg_temp = current["temperature"].mean()
active_irrigation = int((current["irrigation_status"] == "Irrigation ON").sum())
attention_zones = int((current["health"] == "Attention").sum())

m1, m2, m3, m4 = st.columns(4)
m1.metric("Average soil moisture", f"{avg_moisture:.1f}%")
m2.metric("Average temperature", f"{avg_temp:.1f} °C")
m3.metric("Zones irrigating", f"{active_irrigation}/{zone_count}")
m4.metric("Zones needing attention", attention_zones)

# -------------------- Zone status --------------------
st.subheader("📡 Live sensor readings")
display = current.copy()
display["timestamp"] = display["timestamp"].dt.strftime("%H:%M:%S")
st.dataframe(
    display[["zone", "soil_moisture", "temperature", "humidity", "rainfall",
             "irrigation_status", "health"]],
    use_container_width=True,
    hide_index=True
)

# -------------------- Alerts --------------------
st.subheader("🚨 Smart alerts")
alerts = []
for _, row in current.iterrows():
    if row["rainfall"] >= 4:
        alerts.append(f"🌧️ **{row['zone']}**: Irrigation paused because rainfall is detected ({row['rainfall']} mm).")
    elif row["soil_moisture"] < moisture_threshold:
        alerts.append(f"💧 **{row['zone']}**: Soil moisture is low ({row['soil_moisture']}%).")
    if row["temperature"] > temperature_limit:
        alerts.append(f"🌡️ **{row['zone']}**: High temperature detected ({row['temperature']} °C).")
if alerts:
    for alert in alerts:
        st.warning(alert)
else:
    st.success("No active alerts. All farm zones are within configured limits.")

# -------------------- Charts --------------------
left, right = st.columns(2)
with left:
    st.subheader("Soil moisture by zone")
    fig = px.bar(
        current, x="zone", y="soil_moisture", color="health",
        range_y=[0, 100], labels={"soil_moisture": "Soil moisture (%)"}
    )
    fig.add_hline(y=moisture_threshold, line_dash="dash",
                  annotation_text=f"Irrigation threshold: {moisture_threshold}%")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Temperature and humidity")
    long_data = current.melt(
        id_vars="zone", value_vars=["temperature", "humidity"],
        var_name="sensor", value_name="reading"
    )
    fig2 = px.bar(long_data, x="zone", y="reading", color="sensor", barmode="group")
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("📈 Sensor history")
if not history_df.empty:
    history_plot = history_df.copy()
    history_plot["timestamp"] = pd.to_datetime(history_plot["timestamp"])
    selected_zone = st.selectbox("Choose a zone", sorted(history_plot["zone"].unique()))
    zone_history = history_plot[history_plot["zone"] == selected_zone]
    fig3 = px.line(
        zone_history, x="timestamp", y="soil_moisture",
        markers=True, title=f"Soil moisture history — {selected_zone}"
    )
    fig3.add_hline(y=moisture_threshold, line_dash="dash",
                   annotation_text="Irrigation threshold")
    st.plotly_chart(fig3, use_container_width=True)

# -------------------- Explainable automation --------------------
st.subheader("🤖 Irrigation decision logic")
st.write(
    f"The prototype recommends irrigation when soil moisture falls below "
    f"**{moisture_threshold}%**. If rainfall is at least **4 mm**, irrigation is paused "
    "to avoid unnecessary watering. Automatic mode changes the simulated pump status; "
    "it does not control a real pump."
)

csv = history_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download sensor history (CSV)",
    data=csv,
    file_name="smart_agriculture_sensor_history.csv",
    mime="text/csv"
)

st.caption(f"Last generated: {datetime.now().strftime('%d %b %Y, %H:%M:%S')}")

# Streamlit reruns the app after a short pause to simulate live readings.
time.sleep(refresh_seconds)
st.rerun()
