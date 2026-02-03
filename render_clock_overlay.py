#!/usr/bin/env python3

from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import os

# Kobo Aura H2O resolution
WIDTH, HEIGHT = 1080, 1430
margin = 40


def _load_font(size: int):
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


def render_clock_overlay(output_path: str):
    # Transparent full canvas
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    now = datetime.now()
    time_str = now.strftime("%H:%M")

    font_time = _load_font(90)

    # Calculate position exactly like main script
    bbox = draw.textbbox((0, 0), time_str, font=font_time)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    time_x = WIDTH - margin - text_width
    time_y = margin - 10

    # Padding around white patch
    pad = 20

    rect_x0 = time_x - pad
    rect_y0 = time_y - pad
    rect_x1 = time_x + text_width + pad
    rect_y1 = time_y + text_height + pad

    # Draw white patch (opaque)
    draw.rectangle(
        (rect_x0, rect_y0, rect_x1, rect_y1),
        fill=(255, 255, 255, 255)
    )

    # Draw time (black, opaque)
    draw.text(
        (time_x, time_y),
        time_str,
        font=font_time,
        fill=(0, 0, 0, 255)
    )

    img.save(output_path, "PNG")


if __name__ == "__main__":
    render_clock_overlay("clock_overlay.png")
