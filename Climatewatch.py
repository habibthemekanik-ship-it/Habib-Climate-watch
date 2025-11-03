# ClimateWatch 1.0 by Habib — Мониторинг климата для спасения мира
import requests
import pandas as pd
import time
from datetime import datetime, timedelta
from statistics import mean, stdev

# ============ SETTINGS ============
LOCATION = {"lat": 38.5, "lon": 68.8}  # Душанбе
POLL_INTERVAL_SEC = 3600  # Каждый час
TEMP_THRESHOLD_Z = 3.0  # Порог тревоги
HIST_DAYS = 7

def fetch_hourly_temperature(lat, lon):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m&timezone=UTC"
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    data = r.json()
    df = pd.DataFrame({
        "time": pd.to_datetime(data["hourly"]["time"]),
        "temp": data["hourly"]["temperature_2m"]
    })
    return df

def detect_anomaly(temps):
    if len(temps) < 24:
        return False, None
    mu = mean(temps)
    sigma = stdev(temps) if len(temps) > 1 else 0.0
    latest = temps[-1]
    z = (latest - mu) / sigma if sigma > 0 else 0.0
    return abs(z) >= TEMP_THRESHOLD_Z, {"z": z, "latest": latest, "mean": mu}

def main():
    buffer = []
    while True:
        try:
            df = fetch_hourly_temperature(LOCATION["lat"], LOCATION["lon"])
            cutoff = datetime.utcnow() - timedelta(days=HIST_DAYS)
            df_hist = df[df["time"] >= cutoff]
            temps = df_hist["temp"].tolist()
            buffer = temps

            anomaly, meta = detect_anomaly(buffer)
            if anomaly:
                print(f"🚨 АНОМАЛИЯ! Темп: {meta['latest']}°C (z={meta['z']:.2f}). Среднее: {meta['mean']:.2f}°C")
            print(f"{datetime.utcnow()}: Temp = {temps[-1] if temps else 'N/A'}°C")

        except Exception as e:
            print("ERROR:", e)

        time.sleep(POLL_INTERVAL_SEC)

if __name__ == "__main__":
    main()
