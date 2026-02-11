import os
import json
import requests
from datetime import datetime, timedelta, timezone
from weather_theme import get_eink_icon_for_weather_id

ONECALL_URL = "https://api.openweathermap.org/data/3.0/onecall"
CACHE_DIR = "cache"
CACHE_FILE = os.path.join(CACHE_DIR, "onecall_cache.json")
CACHE_MAX_AGE = 300  # seconds (5 minutes)


# -------------------------------------------------------------------
# Internal cache helpers
# -------------------------------------------------------------------

def _ensure_cache_dir():
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)


def _is_cache_valid():
    if not os.path.exists(CACHE_FILE):
        return False

    mtime = os.path.getmtime(CACHE_FILE)
    age = datetime.now().timestamp() - mtime
    return age < CACHE_MAX_AGE


def _load_cache():
    with open(CACHE_FILE, "r") as f:
        return json.load(f)


def _save_cache(data):
    _ensure_cache_dir()
    with open(CACHE_FILE, "w") as f:
        json.dump(data, f)


# -------------------------------------------------------------------
# Core fetch (single call)
# -------------------------------------------------------------------

def _fetch_onecall(key, lat, lon):
    params = {
        "lat": lat,
        "lon": lon,
        "units": "metric",
        "appid": key,
        "lang": "it",
        "exclude": "minutely,alerts"
    }

    resp = requests.get(ONECALL_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    _save_cache(data)
    return data


def _get_data(key, lat, lon):
    if _is_cache_valid():
        return _load_cache()
    return _fetch_onecall(key, lat, lon)


# -------------------------------------------------------------------
# Public API
# -------------------------------------------------------------------

def get_meteo(key, lat, lon):
    data = _get_data(key, lat, lon)

    current = data["current"]
    wid = current["weather"][0]["id"]
    icon_char = get_eink_icon_for_weather_id(wid)

    return {
        "temperature": current["temp"],
        "feels_like": current["feels_like"],
        "humidity": current["humidity"],
        "pressure": current["pressure"],
        "description": current["weather"][0]["description"],
        "windspeed": current["wind_speed"],
        "weather_id": wid,
        "icon_char": icon_char,
    }


def get_next24h_precip_and_temp(key, lat, lon):
    data = _get_data(key, lat, lon)

    tz_offset = data["timezone_offset"]

    now_utc = datetime.now(timezone.utc)
    now_local = now_utc + timedelta(seconds=tz_offset)
    end_local = now_local + timedelta(hours=24)

    hist = []

    for hour in data["hourly"]:
        dt_utc = datetime.fromtimestamp(hour["dt"], tz=timezone.utc)
        dt_local = dt_utc + timedelta(seconds=tz_offset)

        if not (now_local <= dt_local < end_local):
            continue

        rain_mm = float(hour.get("rain", {}).get("1h", 0.0))

        hist.append({
            "time": dt_local,
            "precip_mm": rain_mm,
            "precip_probability": float(hour.get("pop", 0.0)),
            "temp_c": float(hour["temp"]),
        })

    hist.sort(key=lambda x: x["time"])
    return hist


def get_today_precip_histogram(key, lat, lon):
    data = _get_data(key, lat, lon)

    tz_offset = data["timezone_offset"]

    now_utc = datetime.now(timezone.utc)
    now_local = now_utc + timedelta(seconds=tz_offset)
    today_local_date = now_local.date()

    hist = []

    for hour in data["hourly"]:
        dt_utc = datetime.fromtimestamp(hour["dt"], tz=timezone.utc)
        dt_local = dt_utc + timedelta(seconds=tz_offset)

        if dt_local.date() != today_local_date:
            continue

        rain_mm = float(hour.get("rain", {}).get("1h", 0.0))

        hist.append({
            "time": dt_local,
            "precip_mm": rain_mm,
        })

    hist.sort(key=lambda x: x["time"])
    return hist
