#!/usr/bin/env python3

import os
import sys
from weather3 import get_meteo, get_next24h_precip_and_temp


def main():
    # --- Read environment variables ---
    key = os.getenv("OPENWEATHER_API_KEY")
    lat = os.getenv("OPENWEATHER_API_LAT")
    lon = os.getenv("OPENWEATHER_API_LON")

    if not key or not lat or not lon:
        print("ERROR: Missing environment variables.")
        print("Please export:")
        print("  OPENWEATHER_API_KEY")
        print("  OPENWEATHER_LAT")
        print("  OPENWEATHER_LON")
        sys.exit(1)

    lat = float(lat)
    lon = float(lon)

    print("=== Testing weather3 API ===")
    print(f"Location: lat={lat}, lon={lon}")
    print()

    # --- Current weather ---
    current = get_meteo(key, lat, lon)

    print("---- Current Weather ----")
    print(f"Temperature:   {current['temperature']} °C")
    print(f"Feels like:    {current['feels_like']} °C")
    print(f"Humidity:      {current['humidity']} %")
    print(f"Pressure:      {current['pressure']} hPa")
    print(f"Wind speed:    {current['windspeed']} m/s")
    print(f"Description:   {current['description']}")
    print()

    # --- Next 24 hours ---
    forecast = get_next24h_precip_and_temp(key, lat, lon)

    print("---- Next 24h Hourly Forecast ----")
    for entry in forecast:
        t = entry["time"].strftime("%Y-%m-%d %H:%M")
        temp = entry["temp_c"]
        rain = entry["precip_mm"]
        pop = entry["precip_probability"] * 100

        print(f"{t} | {temp:5.1f} °C | Rain: {rain:4.1f} mm | POP: {pop:5.1f}%")

    print()
    print("Done.")


if __name__ == "__main__":
    main()
