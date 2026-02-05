#!/usr/bin/env python3

from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from draw_clock import draw_clock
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
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0,0,0,0))
    draw = ImageDraw.Draw(img)

    draw_clock(
        draw,
        width=WIDTH,
        margin=margin,
        y_start=margin,
        font_size=90,
        with_patch=True,
        patch_padding=20
    )

    img.save(output_path, "PNG")

if __name__ == "__main__":
    render_clock_overlay("clock_overlay.png")
