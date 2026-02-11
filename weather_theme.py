def classify_condition(weather_id: int) -> str:
    """
    Converte l'ID OpenWeather in una condizione logica semplificata.
    """
    if 200 <= weather_id <= 232:
        return "temporale"
    if 300 <= weather_id <= 321:
        return "pioggerella"
    if 500 <= weather_id <= 531:
        return "pioggia"
    if 600 <= weather_id <= 622:
        return "neve"
    if 701 <= weather_id <= 781:
        return "nebbia"
    if weather_id == 800:
        return "sereno"
    if 801 <= weather_id <= 804:
        return "nuvoloso"
    return "N/A"


ICON_SET_EINK = {
    # tema compatto e leggibile su e-ink
    "sereno":        "☀",
    "nuvoloso":       "☁",
    "pioggia":         "🌧",
    "pioggerella":      "🌦",
    "temporale": "⛈",
    "neve":         "❄",
    "nebbia":         "🌫",
    "N/A":      "？", # fallback
}

def get_eink_icon_for_weather_id(weather_id: int) -> str:
    """
    Ritorna un singolo carattere/emoji da mostrare su schermo e-ink.
    """
    cond = classify_condition(weather_id)
    return ICON_SET_EINK.get(cond, ICON_SET_EINK["N/A"])
