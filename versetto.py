import re
import requests
from liturgia import get_gospel_of_the_day


URL = "https://dailyverses.net/get/verse.js?language=cei"

def get_versetto_del_giorno_daily_verses():
    resp = requests.get(URL)
    resp.raise_for_status()

    js = resp.text

    # Estrae la stringa HTML dal JS
    match = re.search(r"innerHTML\s*=\s*'(.+)'", js)
    if not match:
        raise ValueError("Impossibile trovare il contenuto innerHTML")

    html_escaped = match.group(1)

    # Decodifica sequenze \u003c / \u003e SENZA rovinare gli accenti
    html = html_escaped.encode("latin1").decode("unicode_escape")

    # Estrai versetto
    verso_match = re.search(r'<div class="dailyVerses bibleText">(.*?)</div>', html, re.S)
    reference_match = re.search(r'<a href="[^"]+"[^>]*>(.*?)</a>', html)

    versetto = ""
    testo = verso_match.group(1).strip()
    riferimento = reference_match.group(1).strip()

    return "", "", versetto, riferimento, testo

def get_versetto_del_giorno_laparola():
    gospel = get_gospel_of_the_day()
    return gospel.page_date, gospel.saints, gospel.quote, gospel.verses, gospel.text

def get_versetto_del_giorno(source = "laparola.net"):
    if source == "daily_verses":
        return get_versetto_del_giorno_daily_verses()
    if source == "laparola.net":
        return get_versetto_del_giorno_laparola()
    else:
        raise ValueError(f"Source '{source}' non supportato")

