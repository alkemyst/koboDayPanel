#!/usr/bin/env python3

import os

from versetto import get_versetto_del_giorno
from weather import get_meteo, get_next24h_precip_and_temp
from calendar_events import get_today_events

def main():
    # --- API key OpenWeather ---
    ow_api_key = os.getenv("OPENWEATHER_API_KEY")
    ow_api_town_code = os.getenv("OPENWEATHER_API_TOWN_CODE")
    if not ow_api_key:
        raise RuntimeError("OPENWEATHER_API_KEY non è impostata.")
    if not ow_api_town_code:
        raise RuntimeError("OPENWEATHER_API_TOWN_CODE non è impostata.")

    # Versetto
    versetto, riferimento = get_versetto_del_giorno()
    print("Versetto:", versetto)
    print("Riferimento:", riferimento)
    print()

    # Meteo attuale
    meteo = get_meteo(ow_api_key, ow_api_town_code)
    print("📍 Meteo attuale:")
    print(f"Icona: {meteo['icon_char']}")
    print(f"Descrizione: {meteo['description']}")
    print(f"Temperatura: {meteo['temperature']} °C")
    print(f"Vento: {meteo['windspeed']} m/s")
    print(f"Umidità {meteo['humidity']} %")
    print()

    # Istogramma precipitazioni + temperature prossime 24 ore
    hist24 = get_next24h_precip_and_temp(ow_api_key, ow_api_town_code)
    print("🌧 Previsioni precipitazioni prossime 24 ore (mm / 3h) + temperatura:")

    if not hist24:
        print("  Nessun dato di previsione.")
    else:
        for entry in hist24:
            tlabel = entry["time"].strftime("%H:%M")
            mm = entry["precip_mm"]
            temp = entry["temp_c"]

            if mm <= 0:
                bar = ""
            else:
                blocks = max(1, int(round(mm)))  # 1 blocco per mm, min 1 se >0
                bar = "▇" * blocks

            print(f"  {tlabel}  {mm:4.1f} mm  {bar}   {temp:4.1f} °C")
    
    # --- Calendario ---
    events = get_today_events()
    print("📅 Appuntamenti di oggi:")

    if not events:
        print("  Nessun evento di oggi.")
    else:
        for ev in events:
            if ev["all_day"]:
                print(f"  [Oggi] {ev['summary']}")
            else:
                start = ev["start"].strftime("%H:%M")
                end = ev["end"].strftime("%H:%M") if ev["end"] else ""
                print(f"  {start}-{end}  {ev['summary']}")


if __name__ == "__main__":
    main()
