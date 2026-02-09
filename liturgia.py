from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, asdict
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Optional

import requests
from bs4 import BeautifulSoup, Tag

URL = "https://www.laparola.it/romano/liturgia-della-parola/"
TZ = ZoneInfo("Europe/Zurich")
CACHE_DIR = "cache"


@dataclass
class GospelData:
    date: str
    url: str
    fetched_at: str
    quote: str
    verses: str
    text: str


def _today_iso(tz: ZoneInfo = TZ) -> str:
    return datetime.now(tz).date().isoformat()


def _cache_path(day_iso: str, cache_dir: str) -> str:
    return os.path.join(cache_dir, f"{day_iso}.json")


def _normalize_spaces(s: str) -> str:
    return " ".join((s or "").split()).strip()


def fetch_page_html(url: str = URL, timeout: int = 20) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; gospel-fetcher/1.0)"
    }
    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()
    return r.text


def _find_strong_tag(soup: BeautifulSoup, text_exact: str) -> Optional[Tag]:
    target = _normalize_spaces(text_exact).lower()
    for strong in soup.find_all("strong"):
        t = _normalize_spaces(strong.get_text(" ", strip=True)).lower()
        if t == target:
            return strong
    return None


def _next_p_after(tag: Tag) -> Optional[Tag]:
    cur = tag
    while cur is not None:
        cur = cur.find_next()
        if isinstance(cur, Tag) and cur.name == "p":
            return cur
    return None



def standardize_gospel_ref(verses_line: str) -> str:
    """
    Input tipico: 'Dal Vangelo secondo Marco 6,53-56'
    Output:        'Marco 6,53–56'
    Se non riesce a parsare, ritorna una versione ripulita della stringa.
    """
    s = " ".join((verses_line or "").split()).strip()

    # rimuove eventuale '+' iniziale già tolto altrove, ma ok anche se presente
    s = s.lstrip("+").strip()

    # Cerca: "Dal Vangelo secondo <Libro> <Rif>"
    # Libro: parole (anche con apostrofi/accents), es: "Marco", "Giovanni"
    # Rif: qualcosa tipo 6,53-56 oppure 6,53–56
    m = re.search(
        r"dal\s+vangelo\s+secondo\s+(?P<book>[A-Za-zÀ-ÿ'’]+)\s+(?P<ref>\d+,\d+(?:[-–]\d+)?)",
        s,
        flags=re.IGNORECASE,
    )
    if not m:
        # fallback: prova a prendere l'ultima parte "Libro ...numeri"
        m2 = re.search(r"(?P<book>[A-Za-zÀ-ÿ'’]+)\s+(?P<ref>\d+,\d+(?:[-–]\d+)?)$", s)
        if not m2:
            return s.strip()
        book = m2.group("book")
        ref = m2.group("ref")
    else:
        book = m.group("book")
        ref = m.group("ref")

    # normalizza dash
    ref = ref.replace("-", "–")  # en dash
    return f"{book} {ref}".strip()


def parse_gospel_from_html(html: str) -> tuple[str, str, str]:
    soup = BeautifulSoup(html, "html.parser")

    vangelo_strong = _find_strong_tag(soup, "VANGELO")
    if not vangelo_strong:
        raise ValueError("Sezione 'VANGELO' non trovata.")

    # ---- QUOTE ----
    quote = ""
    p = _next_p_after(vangelo_strong)
    while p:
        em = p.find("em")
        if em:
            quote = _normalize_spaces(em.get_text(" ", strip=True))
            break
        p = p.find_next("p")

    if not quote:
        raise ValueError("Citazione sotto 'VANGELO' non trovata.")

    # ---- VERSES ----
    verses = ""
    dal_vangelo_strong = None
    for strong in soup.find_all("strong"):
        t = _normalize_spaces(strong.get_text(" ", strip=True))
        if t.lower().startswith("+ dal vangelo"):
            dal_vangelo_strong = strong
            raw_verses = t.lstrip("+").strip()
            verses = standardize_gospel_ref(raw_verses)
            break

    if not verses or not dal_vangelo_strong:
        raise ValueError("Riga '+ Dal Vangelo ...' non trovata.")

    # ---- FULL TEXT ----
    paragraphs: list[str] = []
    p = _next_p_after(dal_vangelo_strong)

    while p:
        txt = _normalize_spaces(p.get_text(" ", strip=True))

        if txt.lower() == "parola del signore.":
            break

        if p.find("strong"):
            strong_text = _normalize_spaces(
                p.find("strong").get_text(" ", strip=True)
            ).lower()
            if strong_text == "omelia":
                break

        if txt and txt != quote and txt != verses:
            paragraphs.append(txt.strip())

        p = p.find_next("p")

    full_text = "\n\n".join(paragraphs).strip()

    return quote.strip(), verses.strip(), full_text.strip()


def get_gospel_of_the_day(
    url: str = URL,
    cache_dir: str = CACHE_DIR,
    tz: ZoneInfo = TZ,
    force_refresh: bool = False,
) -> GospelData:

    day = _today_iso(tz)
    os.makedirs(cache_dir, exist_ok=True)
    path = _cache_path(day, cache_dir)

    if not force_refresh and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return GospelData(**data)

    html = fetch_page_html(url=url)
    quote, verses, text = parse_gospel_from_html(html)

    result = GospelData(
        date=day,
        url=url,
        fetched_at=datetime.now(tz).isoformat(timespec="seconds"),
        quote=quote.strip(),
        verses=verses.strip(),
        text=text.strip(),
    )

    with open(path, "w", encoding="utf-8") as f:
        json.dump(asdict(result), f, ensure_ascii=False, indent=2)

    return result
