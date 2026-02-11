import requests
from datetime import datetime, timedelta, timezone
from weather_theme import get_eink_icon_for_weather_id  # se lo usi già

def get_meteo(key, lat, lon):
    """
    Come prima: meteo attuale.
    """
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": lat,
        "lon": lon,
        "units": "metric",
        "appid": key,
        "lang" : "it",
    }

    resp = requests.get(url, params=params)
    resp.raise_for_status()
    data = resp.json()

    wid = data["weather"][0]["id"]
    icon_char = get_eink_icon_for_weather_id(wid)

    meteo = {
        "temperature": data["main"]["temp"],
        "feels_like": data["main"]["feels_like"],
        "humidity": data["main"]["humidity"],
        "pressure": data["main"]["pressure"],
        "description": data["weather"][0]["description"],
        "windspeed": data["wind"]["speed"],
        "weather_id": wid,
        "icon_char": icon_char,
    }

    return meteo


def get_next24h_precip_and_temp(key, lat, lon):
    """
    Usa /data/2.5/forecast per ottenere precipitazioni e temperature
    previste nelle prossime 24 ore, come lista di
    {time, precip_mm, temp_c}.
    """
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "lat": lat,
        "lon": lon,
        "units": "metric",
        "appid": key,
        "lang" : "it",
    }

    resp = requests.get(url, params=params)
    resp.raise_for_status()
    data = resp.json()

    tz_offset = data["city"]["timezone"]  # seconds offset from UTC

    # Ora locale nella zona della città
    now_utc = datetime.now(timezone.utc)
    now_local = now_utc + timedelta(seconds=tz_offset)
    end_local = now_local + timedelta(hours=24)

    hist = []

    for item in data["list"]:
        dt_utc = datetime.fromtimestamp(item["dt"], tz=timezone.utc)
        dt_local = dt_utc + timedelta(seconds=tz_offset)

        # Finestra prossime 24 ore
        if not (now_local <= dt_local < end_local):
            continue

        rain = item.get("rain") or {}
        rain_mm = float(rain.get("3h", 0.0))

        temp_c = float(item["main"]["temp"])

        hist.append({
            "time": dt_local,
            "precip_mm": rain_mm,
            "temp_c": temp_c,
        })

    hist.sort(key=lambda x: x["time"])
    return hist

def get_today_precip_histogram(key, lat, lon):
    """
    Usa /data/2.5/forecast per ottenere le precipitazioni previste
    oggi (rain["3h"] in mm) come lista di {time, precip_mm}.
    """
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "lat": lat,
        "lon": lon,
        "units": "metric",
        "appid": key,
        "lang" : "it",
    }

    resp = requests.get(url, params=params)
    resp.raise_for_status()
    data = resp.json()

    tz_offset = data["city"]["timezone"]  # seconds offset from UTC

    # Data locale di "oggi" per quella location
    now_utc = datetime.now(timezone.utc)
    now_local = now_utc + timedelta(seconds=tz_offset)
    today_local_date = now_local.date()

    hist = []

    for item in data["list"]:
        dt_utc = datetime.fromtimestamp(item["dt"], tz=timezone.utc)
        dt_local = dt_utc + timedelta(seconds=tz_offset)

        if dt_local.date() != today_local_date:
            continue

        rain_mm = 0.0
        rain = item.get("rain") or {}
        if "3h" in rain:
            rain_mm = float(rain["3h"])

        hist.append({
            "time": dt_local,
            "precip_mm": rain_mm,
        })

    # Ordinato per ora
    hist.sort(key=lambda x: x["time"])
    return hist
