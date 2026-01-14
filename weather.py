import requests
from weather_theme import get_eink_icon_for_weather_id

def get_meteo(key, town_code):
    """
    Ritorna i dati meteo attuali (OpenWeather).
    key = la tua chiave personale OpenWeatherMap.
    town_code = il valore numerico che indica la tua città
    """
    url = (
        "https://api.openweathermap.org/data/2.5/weather"
        f"?id={town_code}"
        "&units=metric"
        f"&appid={key}"
    )

    resp = requests.get(url)
    resp.raise_for_status()
    data = resp.json()

    wid = data["weather"][0]["id"]
    icon_char = get_eink_icon_for_weather_id(wid)

    # Estrai i campi utili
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
