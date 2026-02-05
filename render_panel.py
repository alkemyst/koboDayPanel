#!/usr/bin/env python3

import os
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

from versetto import get_versetto_del_giorno
from weather import get_meteo, get_next24h_precip_and_temp
from calendar_events import get_day_events

# Kobo Aura H2O resolution (portrait)
WIDTH, HEIGHT = 1080, 1430


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    """
    Try a few common fonts; fall back to default if none found.
    """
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


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int):
    """
    Simple word-wrap using draw.textbbox (Pillow 10+).
    """
    words = text.split()
    lines = []
    line = ""

    for word in words:
        test = (line + " " + word).strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        w = bbox[2] - bbox[0]
        if w > max_width and line:
            lines.append(line)
            line = word
        else:
            line = test

    if line:
        lines.append(line)

    return lines


def render_panel(output_path: str):
    # --- Env config ---
    ow_api_key = os.getenv("OPENWEATHER_API_KEY")
    ow_api_town_code = os.getenv("OPENWEATHER_API_TOWN_CODE")
    if not ow_api_key:
        raise RuntimeError("OPENWEATHER_API_KEY non è impostata.")
    if not ow_api_town_code:
        raise RuntimeError("OPENWEATHER_API_TOWN_CODE non è impostata.")

    # --- Data fetch ---
    verse, ref = get_versetto_del_giorno()
    meteo = get_meteo(ow_api_key, ow_api_town_code)
    hist24 = get_next24h_precip_and_temp(ow_api_key, ow_api_town_code)
    events = get_day_events()

    # --- Canvas ---
    img = Image.new("L", (WIDTH, HEIGHT), 255)
    draw = ImageDraw.Draw(img)

    # bigger fonts
    font_huge = _load_font(60)
    font_bigger = _load_font(56)
    font_big = _load_font(44)
    font_reg = _load_font(38)
    font_small = _load_font(26)

    margin = 40
    y = margin

    # --- 0) Date & Time (big header) ---
    now = datetime.now()
    date_str = now.strftime("%d.%m.%Y")
    time_str = now.strftime("%H:%M")

    font_date = _load_font(90)
    font_time = _load_font(90)

    # Date (left)
    draw.text((margin, y), date_str, font=font_date, fill=0)

    # Time (right, very large)
    bbox_time = draw.textbbox((0, 0), time_str, font=font_time)
    time_width = bbox_time[2] - bbox_time[0]

    # Time (right, very large)
    bbox_time = draw.textbbox((0, 0), time_str, font=font_time)
    time_width = bbox_time[2] - bbox_time[0]

    time_x = WIDTH - margin - time_width
    time_y = y - 10

    draw.text(
        (time_x, time_y),
        time_str,
        font=font_time,
        fill=0
    )

    # write coordinates to file
    with open("time_position.txt", "w") as f:
        f.write(f"x={time_x}, y={time_y}\n")


    # Move Y below the tallest element
    header_height = max(font_date.size, font_time.size)
    y += header_height + 40

    # --- 1) Verse text (BIG) ---
    max_text_width = WIDTH - 2 * margin
    verse_lines = _wrap_text(draw, verse, font_big, max_text_width)

    line_height = font_big.size + 12

    for line in verse_lines:
        draw.text((margin, y), line, font=font_big, fill=0)
        y += line_height

    y += 10  # spacing before reference

    # --- 2) Verse reference (right aligned) ---
    bbox = draw.textbbox((0, 0), ref, font=font_reg)
    ref_width = bbox[2] - bbox[0]

    draw.text(
        (WIDTH - margin - ref_width, y),
        ref,
        font=font_reg,
        fill=0
    )

    y += font_reg.size + 40

    # --- 3) Current weather ---
    icon = meteo["icon_char"]
    temp = meteo["temperature"]
    desc = meteo["description"]

    weather_line = f"{icon}  {temp:.1f}°C  {desc}"
    draw.text((margin, y), weather_line, font=font_bigger, fill=0)

    y += 52

    # --- 4) Precip + temp next 24h ---
    hist_top = y + 10
    hist_height = 240  # a bit taller
    hist_bottom = hist_top + hist_height
    left = margin
    right = WIDTH - margin

    # axis
    draw.line((left, hist_bottom, right, hist_bottom), fill=0)

    if hist24:
        max_precip = max(e["precip_mm"] for e in hist24) or 1.0
        n = len(hist24)
        col_w = (right - left) / max(n, 1)

        for i, entry in enumerate(hist24):
            tlabel = entry["time"].strftime("%H:%M")
            mm = entry["precip_mm"]
            tC = entry["temp_c"]

            x_center = left + (i + 0.5) * col_w

            # bar height
            if mm > 0:
                h = int((mm / max_precip) * (hist_height - 40))
                x0 = int(x_center - col_w * 0.3)
                x1 = int(x_center + col_w * 0.3)
                y0 = hist_bottom - h
                y1 = hist_bottom
                draw.rectangle((x0, y0, x1, y1), fill=0)

            label_y = hist_bottom + 6
            # time label
            draw.text((x_center - 25, label_y), tlabel, font=font_small, fill=0)
            # temperature label just below
            draw.text((x_center - 30, label_y + 26), f"{int(round(tC))}°", font=font_small, fill=0)

        y = hist_bottom + 60
    else:
        draw.text((margin, hist_top), "Nessuna previsione disponibile.", font=font_reg, fill=0)
        y = hist_top + 60

    # --- 5) Events in two columns (Today / Tomorrow) ---

    y += 20

    col_gap = 40
    col_width = (WIDTH - 2 * margin - col_gap) // 2

    left_x = margin
    right_x = margin + col_width + col_gap

    title_font = font_bigger
    event_font = font_reg 

    # Titles
    draw.text((left_x, y), "Oggi", font=title_font, fill=0)
    draw.text((right_x, y), "Domani", font=title_font, fill=0)

    y_titles_bottom = y + title_font.size + 20

    # Fetch tomorrow events
    tomorrow_events = get_day_events(offset_days=1)

    y_left = y_titles_bottom
    y_right = y_titles_bottom

    # ---- TODAY COLUMN ----
    if not events:
        draw.text((left_x, y_left), "Nessun evento", font=event_font, fill=0)
    else:
        for ev in events:
            if ev["all_day"]:
                text = f"{ev['summary']}"
            else:
                start = ev["start"].strftime("%H:%M")
                end = ev["end"].strftime("%H:%M") if ev["end"] else ""
                text = f"{start}-{end} {ev['summary']}"

            lines = _wrap_text(draw, text, event_font, col_width)

            for line in lines:
                draw.text((left_x, y_left), line, font=event_font, fill=0)
                y_left += event_font.size + 8

            y_left += 10  # spacing between events

            if y_left > HEIGHT - 40:
                break

    # ---- TOMORROW COLUMN ----
    if not tomorrow_events:
        draw.text((right_x, y_right), "Nessun evento", font=event_font, fill=0)
    else:
        for ev in tomorrow_events:
            if ev["all_day"]:
                text = f"{ev['summary']}"
            else:
                start = ev["start"].strftime("%H:%M")
                end = ev["end"].strftime("%H:%M") if ev["end"] else ""
                text = f"{start}-{end} {ev['summary']}"

            lines = _wrap_text(draw, text, event_font, col_width)

            for line in lines:
                draw.text((right_x, y_right), line, font=event_font, fill=0)
                y_right += event_font.size + 8

            y_right += 10

            if y_right > HEIGHT - 40:
                break


    img.save(output_path, "PNG")


if __name__ == "__main__":
    render_panel("panel.png")
