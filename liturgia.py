from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, asdict
from datetime import date, datetime
from zoneinfo import ZoneInfo
from typing import Optional

import requests
from bs4 import BeautifulSoup, Tag

# Liturgia del giorno ufficiale della Conferenza Episcopale Italiana (CEI).
URL = "https://www.chiesacattolica.it/liturgia-del-giorno/"
timeZone = os.getenv("TIMEZONE")
TZ = ZoneInfo(timeZone)
CACHE_DIR = "cache"

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)

MONTHS = {
    "gennaio": 1,
    "febbraio": 2,
    "marzo": 3,
    "aprile": 4,
    "maggio": 5,
    "giugno": 6,
    "luglio": 7,
    "agosto": 8,
    "settembre": 9,
    "ottobre": 10,
    "novembre": 11,
    "dicembre": 12,
}


@dataclass
class GospelData:
    date: str
    url: str
    fetched_at: str
    page_date: str | None
    saints: str
    quote: str
    verses: str
    text: str


def _today_iso(tz: ZoneInfo = TZ) -> str:
    return datetime.now(tz).date().isoformat()


def _cache_path(day_iso: str, cache_dir: str) -> str:
    return os.path.join(cache_dir, f"{day_iso}.json")


def _normalize_spaces(s: str) -> str:
    return " ".join((s or "").replace("\xa0", " ").split()).strip()


def day_url(day_iso: str, url: str = URL) -> str:
    """URL della liturgia per un giorno preciso (?data-liturgia=YYYYMMDD)."""
    return f"{url}?data-liturgia={day_iso.replace('-', '')}"


def fetch_page_html(url: str = URL, timeout: int = 20) -> str:
    r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    r.raise_for_status()
    return r.text


def parse_page_date(soup: BeautifulSoup) -> str | None:
    """Legge 'venerdì 25 Dicembre 2026' dall'intestazione e ritorna YYYY-MM-DD."""
    # data della liturgia mostrata (segue il giorno richiesto), non il widget "oggi"
    day_tag = soup.find(class_="cci-data-estesa-liturgia") or soup.find(class_="day")
    text = day_tag.get_text(" ", strip=True) if day_tag else soup.get_text(" ", strip=True)

    m = re.search(
        r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(\d{4})",
        text,
        flags=re.IGNORECASE,
    )
    if not m:
        return None

    return f"{int(m.group(3)):04d}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"


def parse_saints_of_the_day(soup: BeautifulSoup, page_date: str | None = None) -> str:
    """
    Santo/memoria del giorno (l'<h5> del widget accanto alla data).
    Il widget mostra sempre *oggi*: lo uso solo se coincide con il giorno
    della liturgia, altrimenti ripiego sul titolo liturgico del giorno.
    """
    day_tag = soup.find(class_="day")
    if day_tag:
        widget_date = None
        m = re.search(
            r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(\d{4})",
            day_tag.get_text(" ", strip=True),
            flags=re.IGNORECASE,
        )
        if m:
            widget_date = (
                f"{int(m.group(3)):04d}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
            )

        if page_date is None or widget_date == page_date:
            h5 = day_tag.find_next("h5")
            if h5:
                saints = _normalize_spaces(h5.get_text(" ", strip=True))
                if saints:
                    return saints

    title = soup.find(class_="cci_content_single_title")
    if title:
        return _normalize_spaces(title.get_text(" ", strip=True)).capitalize()

    return ""


def _gospel_section(soup: BeautifulSoup) -> Optional[Tag]:
    for t in soup.select(".cci-liturgia-giorno-section-title"):
        if _normalize_spaces(t.get_text()).lower() == "vangelo":
            return t
    return None


def parse_gospel_from_html(html: str):
    soup = BeautifulSoup(html, "html.parser")

    page_date = parse_page_date(soup)
    saints = parse_saints_of_the_day(soup, page_date)

    title = _gospel_section(soup)
    if not title:
        raise ValueError("Sezione 'Vangelo' non trovata.")

    # ---- QUOTE: sottotitolo, la "versione breve" del vangelo ----
    quote = ""
    subtitle = title.find_next(class_="cci-liturgia-giorno-section-subtitle")
    content = title.find_next(class_="cci-liturgia-giorno-section-content")
    # il sottotitolo appartiene al vangelo solo se precede il suo contenuto
    if subtitle and content and subtitle.sourceline is not None and content.sourceline is not None:
        if subtitle.sourceline <= content.sourceline:
            quote = _normalize_spaces(subtitle.get_text(" ", strip=True))
    elif subtitle:
        quote = _normalize_spaces(subtitle.get_text(" ", strip=True))

    if not content:
        raise ValueError("Testo del vangelo non trovato.")

    # ---- VERSES: il riferimento linkato a BibbiaEdu, es. 'Lc 6,27-38' ----
    verses = ""
    link = content.select_one(".bibbiaedu-linked a")
    if link:
        verses = _normalize_spaces(link.get_text(" ", strip=True))
    if not verses:
        m = re.search(
            r"\b([1-3]?\s?[A-Za-zÀ-ÿ]{2,4})\s(\d+,\s?\d+[\d,.\-–\s]*)",
            _normalize_spaces(content.get_text(" ", strip=True)),
        )
        if m:
            verses = _normalize_spaces(f"{m.group(1)} {m.group(2)}")
    if not verses:
        raise ValueError("Riferimento del vangelo non trovato.")

    # ---- FULL TEXT ----
    # Il vangelo puo' stare in <p> separati oppure tutto in un <p> con <br>:
    # prendo il testo del blocco, taglio l'intestazione fino al riferimento
    # e mi fermo a "Parola del Signore."
    raw = content.get_text("\n", strip=True)
    raw = raw.replace("\xa0", " ")

    lines = []
    started = False
    for line in raw.split("\n"):
        line = _normalize_spaces(line)
        if not line:
            continue
        if not started:
            # salta l'intestazione: 'Dal Vangelo secondo ...' e il riferimento
            if line == verses or line.lower().startswith("dal vangelo secondo"):
                continue
            started = True
        if line.lower() == "parola del signore.":
            break
        lines.append(line)

    full_text = " ".join(lines).strip()

    if not quote:
        # ripiego: prima frase del vangelo
        quote = full_text.split("\n\n")[0] if full_text else ""

    # en dash negli intervalli di versetti: 'Lc 6,27-38' -> 'Lc 6,27–38'
    verses = verses.replace("-", "–")

    return (
        page_date,
        saints.strip(),
        quote.strip(),
        verses.strip(),
        full_text.strip(),
    )


def get_gospel_of_the_day(
    url: str = URL,
    cache_dir: str = CACHE_DIR,
    tz: ZoneInfo = TZ,
    force_refresh: bool = False,
) -> GospelData:

    today = _today_iso(tz)
    os.makedirs(cache_dir, exist_ok=True)
    path = _cache_path(today, cache_dir)

    # ---- Cache read ----
    if not force_refresh and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return GospelData(**data)

    # ---- Fetch (chiedo esplicitamente il giorno di oggi) ----
    page_url = day_url(today, url)
    html = fetch_page_html(url=page_url)

    page_date, saints, quote, verses, text = parse_gospel_from_html(html)

    result = GospelData(
        date=today,
        page_date=page_date,
        url=page_url,
        fetched_at=datetime.now(tz).isoformat(timespec="seconds"),
        saints=saints.strip(),
        quote=quote.strip(),
        verses=verses.strip(),
        text=text.strip(),
    )

    # ---- Cache write ONLY if page matches today ----
    if page_date == today:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(asdict(result), f, ensure_ascii=False, indent=2)

    return result


if __name__ == "__main__":
    g = get_gospel_of_the_day(force_refresh=True)
    print(g.page_date, "|", g.saints)
    print(g.quote)
    print(g.verses)
