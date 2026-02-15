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
timeZone=os.getenv("TIMEZONE")
TZ = ZoneInfo(timeZone)
CACHE_DIR = "cache"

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
    return " ".join((s or "").split()).strip()


import re


def parse_page_date(soup: BeautifulSoup) -> str | None:
    """
    Cerca una data nel formato tipo:
    'Lunedì 10 febbraio 2026'
    e la converte in YYYY-MM-DD.
    Se non trovata ritorna None.
    """

    text = soup.get_text(" ", strip=True)

    m = re.search(
        r"\b(\d{1,2})\s+(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)\s+(\d{4})",
        text,
        flags=re.IGNORECASE,
    )

    if not m:
        return None

    day = int(m.group(1))
    month_name = m.group(2).lower()
    year = int(m.group(3))

    months = {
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

    month = months[month_name]
    return f"{year:04d}-{month:02d}-{day:02d}"

def parse_saints_of_the_day(soup: BeautifulSoup) -> str:
    """
    Estrae i santi prendendo il testo tra il primo e il secondo <br>
    dopo la data.
    """

    date_re = re.compile(
        r"\b\d{1,2}\s+(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)\s+\d{4}\b",
        flags=re.IGNORECASE,
    )

    # trova <strong> con la data
    for strong in soup.find_all("strong"):
        if strong.string and date_re.search(strong.string):

            p = strong.find_parent("p")
            if not p:
                continue

            br_tags = p.find_all("br")
            if len(br_tags) < 2:
                continue

            # testo tra primo e secondo <br>
            text_parts = []
            for sibling in br_tags[0].next_siblings:
                if sibling == br_tags[1]:
                    break
                if isinstance(sibling, str):
                    text_parts.append(sibling.strip())
                else:
                    text_parts.append(sibling.get_text(strip=True))

            saints = " ".join(t for t in text_parts if t).strip()
            return saints

    return ""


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

from bs4 import NavigableString

def _quote_from_same_p(strong_tag: Tag) -> str:
    """
    Se la pagina è tipo:
      <p><strong>VANGELO<br/></strong> CITAZIONE ...</p>
    estrae la citazione prendendo tutto ciò che segue il <strong> nello stesso <p>.
    """
    p = strong_tag.find_parent("p")
    if not p:
        return ""

    # Prendi tutto ciò che viene DOPO lo <strong> dentro lo stesso <p>
    parts = []
    for node in strong_tag.next_siblings:
        if isinstance(node, Tag) and node.name == "br":
            continue
        if isinstance(node, NavigableString):
            t = str(node).strip()
            if t:
                parts.append(t)
        elif isinstance(node, Tag):
            t = node.get_text(" ", strip=True)
            if t:
                parts.append(t)

    quote = _normalize_spaces(" ".join(parts))

    # Se per caso ha incluso di nuovo "VANGELO" o roba strana, pulisci
    quote = re.sub(r"^\s*VANGELO\s*", "", quote, flags=re.IGNORECASE).strip()
    return quote

def parse_gospel_from_html(html: str):
    soup = BeautifulSoup(html, "html.parser")

    page_date = parse_page_date(soup)
    saints = parse_saints_of_the_day(soup)

    vangelo_strong = _find_strong_tag(soup, "VANGELO")
    if not vangelo_strong:
        raise ValueError("Sezione 'VANGELO' non trovata.")

    # ---- QUOTE ----
    quote = _quote_from_same_p(vangelo_strong)

    if not quote:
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
    paragraphs = []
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

        if txt:
            paragraphs.append(txt)

        p = p.find_next("p")

    full_text = "\n\n".join(paragraphs).strip()

    # ✅ ORA ritorna 5 valori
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

    # ---- Fetch ----
    html = fetch_page_html(url=url)

    page_date, saints, quote, verses, text = parse_gospel_from_html(html)

    result = GospelData(
        date=today,
        page_date=page_date,
        url=url,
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

