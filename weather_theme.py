def classify_condition(weather_id: int) -> str:
    """
    Converte l'ID OpenWeather in una condizione logica semplificata.
    """
    if 200 <= weather_id <= 232:
        return "thunderstorm"
    if 300 <= weather_id <= 321:
        return "drizzle"
    if 500 <= weather_id <= 531:
        return "rain"
    if 600 <= weather_id <= 622:
        return "snow"
    if 701 <= weather_id <= 781:
        return "mist"
    if weather_id == 800:
        return "clear"
    if 801 <= weather_id <= 804:
        return "clouds"
    return "unknown"


ICON_SET_EINK = {
    # tema compatto e leggibile su e-ink
    "clear":        "☀",   # sereno
    "clouds":       "☁",   # nuvoloso
    "rain":         "🌧",   # pioggia
    "drizzle":      "🌦",   # pioggerella
    "thunderstorm": "⛈",   # temporale
    "snow":         "❄",   # neve
    "mist":         "🌫",   # nebbia / foschia
    "unknown":      "？",   # fallback
}

def get_eink_icon_for_weather_id(weather_id: int) -> str:
    """
    Ritorna un singolo carattere/emoji da mostrare su schermo e-ink.
    """
    cond = classify_condition(weather_id)
    return ICON_SET_EINK.get(cond, ICON_SET_EINK["unknown"])
