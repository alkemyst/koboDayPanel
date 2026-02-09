from datetime import datetime
from PIL import ImageFont
import os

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


def draw_clock(draw, width, margin,
               y_start=40,
               font_size=90,
               fill=(0,0,0,255),
               with_patch=False,
               patch_padding=20):
    """
    Draw clock on a given ImageDraw context.

    Returns:
        (time_x, time_y, bbox_width, bbox_height)
    """

    now = datetime.now()
    time_str = now.strftime("%H:%M")

    font = load_font(font_size)

    bbox = draw.textbbox((0, 0), time_str, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    time_x = width - margin - text_width
    time_y = y_start

    if with_patch:
        rect_x0 = time_x - patch_padding
        rect_y0 = time_y - patch_padding
        rect_x1 = time_x + text_width + patch_padding
        rect_y1 = time_y + text_height + patch_padding

        # assume RGBA if patch requested
        draw.rectangle(
            (rect_x0, rect_y0, rect_x1, rect_y1),
            fill=(255,255,255,255))
        draw.text((time_x, time_y), time_str, font=font, fill=(0,0,0,255))
    else:
        draw.text((time_x, time_y), time_str, font=font, fill=fill)

    return time_x, time_y, text_width, text_height
