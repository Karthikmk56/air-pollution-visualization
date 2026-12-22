"""
Air Pollution Big Data Visualization.

Loads hourly air-quality CSVs for major Chinese cities (2023),
350,000+ rows across 50+ files, and builds interactive Plotly
trend charts plus a Folium geographic map for PM2.5, PM10, O3,
NO2, SO2, CO, and AQI.

Kent State University. My role: chart implementation.
Usage: python visualize.py data/   (folder of daily CSV files)
"""
import glob
import os
import sys

import folium
import pandas as pd
import plotly.express as px

POLLUTANTS = ["PM2.5", "PM10", "O3", "NO2", "SO2", "CO", "AQI"]


def load_data(folder):
    files = sorted(glob.glob(os.path.join(folder, "*.csv")))
    frames = [pd.read_csv(f, parse_dates=["timestamp"]) for f in files]
    df = pd.concat(frames, ignore_index=True)
    print(f"Loaded {len(df):,} rows from {len(files)} files")
    return df


def trend_chart(df, metric="PM2.5"):
    daily = (df.groupby([df["timestamp"].dt.date, "city"])[metric]
               .mean().reset_index()
               .rename(columns={"timestamp": "date"}))
    fig = px.line(daily, x="date", y=metric, color="city",
                  title=f"Daily average {metric} by city (2023)")
    fig.write_html(f"{metric}_trend.html")
    return fig


def city_map(df, metric="AQI"):
    latest = df.sort_values("timestamp").groupby("city").tail(1)
    m = folium.Map(location=[35.0, 105.0], zoom_start=4)
    for _, row in latest.iterrows():
        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=max(4, row[metric] / 15),
            popup=f"{row['city']}: {metric} = {row[metric]:.0f}",
            color="red" if row[metric] > 150 else "orange" if row[metric] > 100 else "green",
            fill=True,
        ).add_to(m)
    m.save(f"{metric}_map.html")
    return m


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "data"
    df = load_data(folder)
    for metric in POLLUTANTS:
        trend_chart(df, metric)
    city_map(df, "AQI")
    print("Charts written: *_trend.html and AQI_map.html")


if __name__ == "__main__":
    main()
