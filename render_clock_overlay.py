#!/usr/bin/env python3

from PIL import Image, ImageDraw
from header import draw_header

# Kobo Aura H2O resolution
WIDTH, HEIGHT = 1080, 1430
margin = 40


def render_clock_overlay(output_path: str):
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0,0,0,0))
    draw = ImageDraw.Draw(img)

    draw_header(draw, width=WIDTH, margin=margin, with_patch=True)

    img.save(output_path, "PNG")

if __name__ == "__main__":
    render_clock_overlay("clock_overlay.png")
