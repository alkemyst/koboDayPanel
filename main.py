#!/usr/bin/env python3

import os

from versetto import get_versetto_del_giorno
from weather import get_meteo
from calendar_events import get_today_events

def main():
    # --- API key OpenWeather ---
    ow_api_key = os.getenv("OPENWEATHER_API_KEY")
    ow_api_town_code = os.getenv("OPENWEATHER_API_TOWN_CODE")
    if not ow_api_key:
        raise RuntimeError("OPENWEATHER_API_KEY non è impostata.")
    if not ow_api_town_code:
        raise RuntimeError("OPENWEATHER_API_TOWN_CODE non è impostata.")

    # --- Versetto del giorno ---
    versetto, riferimento = get_versetto_del_giorno()
    print("Versetto:", versetto)
    print("Riferimento:", riferimento)
    print()

    # --- Meteo ---
    meteo = get_meteo(ow_api_key, ow_api_town_code)
    print("📍 Meteo attuale:")
    print(f"Descrizione: {meteo['icon_char']} {meteo['description']}")
    print(f"Temperatura: {meteo['temperature']} °C")
    print(f"Vento: {meteo['windspeed']} m/s")
    print(f"Umidità {meteo['humidity']} %")
    print()

    # --- Calendario ---
    events = get_today_events()
    print("📅 Appuntamenti di oggi:")

    if not events:
        print("  Nessun evento di oggi.")
    else:
        for ev in events:
            if ev["all_day"]:
                print(f"  [TUTTO IL GIORNO] {ev['summary']}")
            else:
                start = ev["start"].strftime("%H:%M")
                end = ev["end"].strftime("%H:%M") if ev["end"] else ""
                print(f"  {start}-{end}  {ev['summary']}")

if __name__ == "__main__":
    main()
