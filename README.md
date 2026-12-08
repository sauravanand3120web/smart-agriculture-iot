# Smart Agriculture & Automated Irrigation System

A software-based IoT prototype built with Python and Streamlit. It simulates a farm sensor network and demonstrates how sensor readings can drive irrigation decisions.

## Features

- Simulated soil moisture, temperature, humidity and rainfall sensors
- Multiple virtual farm zones
- Periodically refreshed dashboard
- Configurable soil-moisture and temperature thresholds
- Rule-based irrigation decision logic
- Rainfall-aware irrigation pause
- Alerts for low soil moisture and high temperature
- Sensor history chart and CSV export

## Important project scope

This is an **IoT simulation**, not a physically connected system. The app generates virtual sensor readings in Python. It does not connect to a real soil-moisture sensor, weather station, water pump, Arduino or ESP32. This makes it suitable for demonstrating the software architecture and control logic before hardware integration.

## Run locally

1. Install Python 3.10 or newer.
2. Clone this repository:

   ```bash
   git clone https://github.com/sauravanand3120web/smart-agriculture-iot.git
   cd smart-agriculture-iot
   ```

3. (Recommended) Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows:

   ```bash
   .venv\\Scripts\\activate
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

4. Install dependencies and run:

   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

## Deploy on Streamlit Community Cloud

1. Push `app.py`, `requirements.txt` and `README.md` to a public GitHub repository.
2. Sign in at https://share.streamlit.io/ using GitHub.
3. Select **Create app**, choose your repository and branch, and set the main file path to `app.py`.
4. Deploy. Streamlit will install packages from `requirements.txt`.

## System architecture

```text
Virtual farm sensors
        |
        v
Python sensor simulator
        |
        v
Sensor data processing
        |
        v
Rule-based irrigation engine
        |
        v
Streamlit dashboard
        |
        v
Alerts, charts and CSV export
```

## Irrigation rule

- If soil moisture is below the configured threshold and rainfall is below 4 mm, recommend irrigation.
- If rainfall is 4 mm or higher, pause irrigation.
- Otherwise, keep irrigation off.
- High temperature generates a separate alert.

## Future hardware integration

A future version could replace the simulator with real sensor input from an ESP32, soil-moisture sensor, DHT temperature/humidity sensor, rain sensor and relay-controlled pump. A message broker such as MQTT could transport readings to the application.

## Resume description

**Smart Agriculture & Automated Irrigation System | Python, Streamlit, NumPy, Pandas, Plotly**

Developed a software-based IoT prototype that simulates multi-zone farm sensors and visualizes soil moisture, temperature, humidity and rainfall. Implemented threshold-based irrigation decisions with rainfall-aware shutoff, sensor alerts, historical trend visualization and CSV export through an interactive Streamlit dashboard.
