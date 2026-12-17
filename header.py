"""
Intestazione del pannello: due testi configurabili, in alto a sinistra e in
alto a destra, usati sia dal pannello completo sia dall'aggiornamento al minuto.
"""

import os
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from babel import Locale
from babel.dates import format_time
from PIL import ImageFont

TOPLEFT_FORMAT = os.getenv("PANEL_TOPLEFT_FORMAT", "%d.%m.%Y")
TOPRIGHT_FORMAT = os.getenv("PANEL_TOPRIGHT_FORMAT", "%H:%M")
PANEL_LOCALE = os.getenv("PANEL_LOCALE") or "it_IT"
TIMEZONE = os.getenv("TIMEZONE")

FONT_SIZE = 90
MIN_FONT_SIZE = 30
MIN_GAP = 40  # spazio minimo fra i due testi


def load_font(size: int):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _get_locale() -> Locale:
    # Accetta it, it_CH, it-CH, it_IT.UTF-8
    name = PANEL_LOCALE.split(".")[0].replace("-", "_")
    try:
        return Locale.parse(name)
    except Exception as e:
        print(f"PANEL_LOCALE non valida ({PANEL_LOCALE}): {e}; uso it_IT", file=sys.stderr)
        return Locale.parse("it_IT")


def format_datetime(dt: datetime, fmt: str) -> str:
    """
    strftime, ma con i nomi di giorni e mesi nella lingua di PANEL_LOCALE.
    I nomi vengono da Babel: non serve che il locale sia installato nel sistema.
    %^a, %^b ecc. danno il maiuscolo (GEN), come in glibc.
    """
    loc = _get_locale()
    names = {
        "a": lambda: loc.days["format"]["abbreviated"][dt.weekday()],
        "A": lambda: loc.days["format"]["wide"][dt.weekday()],
        "b": lambda: loc.months["format"]["abbreviated"][dt.month],
        "h": lambda: loc.months["format"]["abbreviated"][dt.month],
        "B": lambda: loc.months["format"]["wide"][dt.month],
        "p": lambda: format_time(dt.time(), "a", locale=loc),
    }

    def replace(m):
        if m.group(2) is None:  # %% resta a strftime
            return m.group(0)
        name = names[m.group(2)]()
        return (name.upper() if m.group(1) else name).replace("%", "%%")

    return dt.strftime(re.sub(r"%(?:%|(\^?)([aAbBhp]))", replace, fmt))


def draw_header(draw, width: int, margin: int, with_patch: bool = False) -> int:
    """
    Disegna i due testi e ritorna l'altezza occupata sotto il margine.

    Con with_patch cancella prima tutta la fascia: i testi possono cambiare
    larghezza da un minuto all'altro, e anche quello a sinistra puo' avere l'ora.
    """
    now = datetime.now(ZoneInfo(TIMEZONE) if TIMEZONE else None)
    left = format_datetime(now, TOPLEFT_FORMAT)
    right = format_datetime(now, TOPRIGHT_FORMAT)

    # Riduce il carattere solo se i due testi non ci stanno affiancati
    size = FONT_SIZE
    while True:
        font = load_font(size)
        left_box = draw.textbbox((0, 0), left, font=font)
        right_box = draw.textbbox((0, 0), right, font=font)
        left_w = left_box[2] - left_box[0]
        right_w = right_box[2] - right_box[0]
        gap = MIN_GAP if left and right else 0
        if left_w + gap + right_w <= width - 2 * margin or size <= MIN_FONT_SIZE:
            break
        size -= 2

    # Le lettere discendenti (g, p) possono superare FONT_SIZE
    height = max(FONT_SIZE, int(left_box[3]), int(right_box[3]))

    if with_patch:
        draw.rectangle((0, 0, width, margin + height), fill=(255, 255, 255, 255))

    draw.text((margin, margin), left, font=font, fill=(0, 0, 0, 255))
    draw.text((width - margin - right_w, margin), right, font=font, fill=(0, 0, 0, 255))

    return height
