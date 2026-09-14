#!/usr/bin/env python3

import os
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

from versetto import get_versetto_del_giorno
from weather import get_meteo, get_next24h_precip_and_temp
from calendar_events import get_day_events
from draw_clock import draw_clock, load_font

ow_use_onecall = os.getenv("OPENWEATHER_USE_ONECALL", "0") == "1"
if ow_use_onecall:
    from weather3 import get_meteo, get_next24h_precip_and_temp
else:
    from weather import get_meteo, get_next24h_precip_and_temp


# Kobo Aura H2O resolution (portrait)
WIDTH, HEIGHT = 1080, 1430

citazione_estesa = False

# Mostra solo l'ora di inizio degli appuntamenti invece dell'intervallo
cal_only_start = os.getenv("CALENDAR_ONLY_START_TIME", "0") == "1"
# Minuti ad apice: 10³² invece di 10:32
cal_superscript = os.getenv("CALENDAR_SUPERSCRIPT_MINUTES", "1") == "1"

SUPERSCRIPT_DIGITS = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def _format_time(dt) -> str:
    if cal_superscript:
        return dt.strftime("%H") + dt.strftime("%M").translate(SUPERSCRIPT_DIGITS)
    return dt.strftime("%H:%M")


def _format_event(ev) -> str:
    if ev["all_day"]:
        return ev["summary"]

    start = _format_time(ev["start"])
    if cal_only_start or not ev["end"]:
        return f"{start} {ev['summary']}"

    # en dash per l'intervallo
    return f"{start}–{_format_time(ev['end'])} {ev['summary']}"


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
    Supports explicit newlines (\n).
    """
    lines = []
    for paragraph in text.split('\n'):
        words = paragraph.split()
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
    ow_api_lon = os.getenv("OPENWEATHER_API_LON")
    ow_api_lat = os.getenv("OPENWEATHER_API_LAT")

    if not ow_api_key:
        raise RuntimeError("OPENWEATHER_API_KEY non è impostata.")
    if not ow_api_lat:
        raise RuntimeError("OPENWEATHER_API_LAT non è impostata.")
    if not ow_api_lon:
        raise RuntimeError("OPENWEATHER_API_LON non è impostata.")

    # --- Data fetch ---
    page_date, saints, verse, ref, text = get_versetto_del_giorno()
    meteo = get_meteo(ow_api_key, ow_api_lat, ow_api_lon)
    hist24 = get_next24h_precip_and_temp(ow_api_key, ow_api_lat, ow_api_lon)
    events = get_day_events()

    # --- Canvas ---
    img = Image.new("RGBA", (WIDTH, HEIGHT), (255, 255, 255, 255)) 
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

    font_date = load_font(90)

    # Date (left)
    draw.text((margin, y), date_str, font=font_date, fill=(0,0,0,255))

    # Clock (right)
    time_x, time_y, tw, th = draw_clock(
      draw,
      width=WIDTH,
      margin=margin,
      y_start=y,
      font_size=90
    )

    header_height = max(font_date.size, th)
    y += header_height + 10
    max_text_width = WIDTH - 2 * margin

    # --- 1a) Santi ---
    if saints!="" :
      saints_lines = _wrap_text(draw, saints, font_small, max_text_width)
      line_height = font_small.size + 12
      for line in saints_lines:
          draw.text((margin, y), line, font=font_small, fill=(0,0,0,255))
          y += line_height
      y+=10

    # --- 1b) Gospel verse (big) ---
    verse_lines = _wrap_text(draw, verse, font_big, max_text_width)
    line_height = font_big.size + 6
    for line in verse_lines:
        draw.text((margin, y), line, font=font_big, fill=(0,0,0,255))
        y += line_height
    y += 0

    # --- 1c) Gospel text (small) ---
    if citazione_estesa and (text!=""):
        text_lines = _wrap_text(draw, text, font_small, max_text_width)
        line_height = font_small.size + 12
        for line in text_lines:
            draw.text((margin, y), line, font=font_small, fill=(0,0,0,255))
            y += line_height
        y += 10  # spacing before reference

    # --- 2) Verse reference (right aligned) ---
    bbox = draw.textbbox((0, 0), ref, font=font_reg)
    ref_width = bbox[2] - bbox[0]

    draw.text(
        (WIDTH - margin - ref_width, y),
        ref,
        font=font_reg,
        fill=(0,0,0,255)
    )

    y += font_reg.size + 40

    # --- 3) Current weather ---
    icon = meteo["icon_char"]
    temp = meteo["temperature"]
    desc = meteo["description"]
    humi = meteo["humidity"]

    weather_line = f"{icon} {temp:.1f}°C {humi}% {desc}"
    draw.text((margin, y), weather_line, font=font_bigger, fill=(0,0,0,255))

    y += 52

    # --- 4) Precip + temp next 24h ---
    hist_top = y + 10
    hist_height = 240
    hist_bottom = hist_top + hist_height
    left = margin
    right = WIDTH - margin - 60

    # axis
    draw.line((left, hist_bottom, right, hist_bottom), fill=(0,0,0,255))

    if hist24:

        # if the API 3.0 (onecall) is used, I expect hourly predictions
        is_hourly = ow_use_onecall

        # scale differently depending on API
        MAX_MM = 6.0 if is_hourly else 20.0

        n = len(hist24)
        col_w = (right - left) / max(n, 1)
    
        # --- Draw bars ---
        for i, entry in enumerate(hist24):

            rain = entry["precip_mm"]

            # convert 3h → mm/h if using 2.5
            if not is_hourly:
                rain = rain / 3.0

            rain_clipped = min(rain, MAX_MM)
            x_center = left + (i + 0.5) * col_w

            if rain_clipped > 0:
                h = int((rain_clipped / MAX_MM) * (hist_height - 40))
                x0 = int(x_center - col_w * 0.3)
                x1 = int(x_center + col_w * 0.3)
                y0 = hist_bottom - h
                y1 = hist_bottom

                shade = 160

                # if OneCall → darken by precipitation probability
                if is_hourly:
                    pop = entry["precip_probability"]
                    shade = int(200 - 120 * pop)

                draw.rectangle(
                    (x0, y0, x1, y1),
                    fill=(shade, shade, shade, 255)
                )
    
        # --- Labels under chart ---
        # row_rain_y = hist_bottom + 8
        # row_temp_y = row_rain_y + font_reg.size + 6
        row_time_y = hist_bottom + 8
        row_temp_y = row_time_y + font_reg.size + 6
    
        for i, entry in enumerate(hist24):
    
            x_center = left + (i + 0.5) * col_w
    
            # Only show label when hour is multiple of 3
            hour_value = entry["time"].hour
            show_label = True
            if is_hourly:
                first_hour_value = hist24[0]["time"].hour
                show_label = ((hour_value - first_hour_value) % 3 == 0)

            if show_label:
    
                # --- TIME ---
                time_label = entry["time"].strftime("%H")
                bbox = draw.textbbox((0, 0), time_label, font=font_reg)
                draw.text(
                    (x_center - (bbox[2] - bbox[0]) // 2, row_time_y),
                    time_label,
                    font=font_reg,
                    fill=(0, 0, 0, 255)
                )
        
                # --- TEMP ---
                temp_label = f"{int(round(entry['temp_c']))}"
                bbox = draw.textbbox((0, 0), temp_label, font=font_reg)
                draw.text(
                    (x_center - (bbox[2] - bbox[0]) // 2, row_temp_y),
                    temp_label,
                    font=font_reg,
                    fill=(0, 0, 0, 255)
                )
        
                # --- RAIN mm/h (label every 3 hours only) ---
                rain = entry["precip_mm"]
                # Convert 3h → mm/h if using 2.5
                if not is_hourly:
                    rain = rain / 3.0

                rain_label = f"{rain:.1f}"

                #bbox = draw.textbbox((0, 0), rain_label, font=font_reg)
                #draw.text(
                #    (x_center - (bbox[2] - bbox[0]) // 2, row_rain_y),
                #    rain_label,
                #    font=font_reg,
                #    fill=(0, 0, 0, 255)
                #)

        # --- Horizontal white segmentation lines (1 mm/h each) ---
        for mm in range(1, int(MAX_MM) + 1):
            y_line = hist_bottom - int((mm / MAX_MM) * (hist_height - 40))
            draw.line(
                (left, y_line, right, y_line),
                fill=(255, 255, 255, 255),  # pure white
                width=3
            )

        # --- Units column on the right ---
        units_x = right + 10
    
        draw.text((units_x, row_time_y), "ora", font=font_small, fill=(0,0,0,255))
        draw.text((units_x, row_temp_y), "°C", font=font_small, fill=(0,0,0,255))
        # draw.text((units_x, row_rain_y), "mm/h", font=font_small, fill=(0,0,0,255))
    
        # Move y below everything
        y = row_time_y + font_small.size + 40
    
    else:
        draw.text((margin, hist_top), "Nessuna previsione disponibile.", font=font_big, fill=(0,0,0,255))
        y = hist_top + 60

    # --- 5) Events in two columns (Today / Tomorrow) ---

    y += 40

    col_gap = 40
    col_width = (WIDTH - 2 * margin - col_gap) // 2

    left_x = margin
    right_x = margin + col_width + col_gap

    title_font = font_bigger
    event_font = font_reg 

    # Titles
    draw.text((left_x, y), "Oggi", font=title_font, fill=(0,0,0,255))
    draw.text((right_x, y), "Domani", font=title_font, fill=(0,0,0,255))

    y_titles_bottom = y + title_font.size + 20

    # Fetch tomorrow events
    tomorrow_events = get_day_events(offset_days=1)

    y_left = y_titles_bottom
    y_right = y_titles_bottom

    # ---- TODAY COLUMN ----
    if not events:
        draw.text((left_x, y_left), "Nessun evento", font=event_font, fill=(0,0,0,255))
    else:
        for ev in events:
            text = _format_event(ev)

            lines = _wrap_text(draw, text, event_font, col_width)

            for line in lines:
                draw.text((left_x, y_left), line, font=event_font, fill=(0,0,0,255))
                y_left += event_font.size + 8

            y_left += 10  # spacing between events

            if y_left > HEIGHT - 40:
                break

    # ---- TOMORROW COLUMN ----
    if not tomorrow_events:
        draw.text((right_x, y_right), "Nessun evento", font=event_font, fill=(0,0,0,255))
    else:
        for ev in tomorrow_events:
            text = _format_event(ev)

            lines = _wrap_text(draw, text, event_font, col_width)

            for line in lines:
                draw.text((right_x, y_right), line, font=event_font, fill=(0,0,0,255))
                y_right += event_font.size + 8

            y_right += 10

            if y_right > HEIGHT - 40:
                break


    img.save(output_path, "PNG")


if __name__ == "__main__":
    render_panel("panel.png")
