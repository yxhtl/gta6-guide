#!/usr/bin/env python3
"""Regenerate css/og-image.png (1200×630). Requires Pillow."""

from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "css" / "og-image.png"
W, H = 1200, 630
FONT_DIR = Path("C:/Windows/Fonts")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


def spaced_text(draw: ImageDraw.ImageDraw, text: str, y: int, face: ImageFont.FreeTypeFont, fill, spacing: int) -> None:
    widths = [draw.textlength(ch, font=face) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = (W - total) / 2
    for ch, width in zip(text, widths):
        draw.text((x, y), ch, font=face, fill=fill)
        x += width + spacing


def main() -> None:
    random.seed(7)
    img = Image.new("RGB", (W, H), (9, 4, 17))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        top = (9, 4, 17)
        bottom = (22, 8, 43)
        row = tuple(round(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(W):
            px[x, y] = row

    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-120, 110, 430, 660), fill=(87, 16, 68))
    gd.ellipse((760, 60, 1360, 660), fill=(8, 64, 82))
    gd.ellipse((390, 260, 830, 620), fill=(38, 20, 77))
    glow = glow.filter(ImageFilter.GaussianBlur(105))
    img = ImageChops.add(img, glow)
    draw = ImageDraw.Draw(img)

    # Retro grid floor.
    horizon = 505
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grid_draw = ImageDraw.Draw(grid)
    for x in range(-500, W + 501, 66):
        grid_draw.line((600, horizon, x, H), fill=(255, 63, 154, 47), width=1)
    for y in (horizon + 18, horizon + 42, horizon + 76, horizon + 120):
        grid_draw.line((0, y, W, y), fill=(56, 232, 242, 42), width=1)
    img = Image.alpha_composite(img.convert("RGBA"), grid).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Low city skyline.
    x = -10
    while x < W:
        width = random.randint(30, 70)
        height = random.randint(26, 92)
        top_y = horizon - height
        draw.rectangle((x, top_y, x + width, horizon), fill=(7, 4, 15))
        for wx in range(x + 7, x + width - 4, 13):
            for wy in range(top_y + 10, horizon - 6, 17):
                if random.random() < 0.24:
                    color = (255, 63, 154) if random.random() < 0.5 else (56, 232, 242)
                    draw.rectangle((wx, wy, wx + 3, wy + 5), fill=color)
        x += width + random.randint(3, 9)
    # Neon horizon.
    draw.rectangle((0, horizon, W, horizon + 2), fill=(255, 63, 154))
    draw.rectangle((0, horizon + 3, W, horizon + 5), fill=(56, 232, 242))

    # Stylised palms, drawn as silhouettes.
    palm = (6, 3, 12)
    for bx, flip in ((92, 1), (1108, -1)):
        top_x = bx + 20 * flip
        draw.line([(bx, horizon), (bx + 8 * flip, 384), (top_x, 274)], fill=palm, width=13, joint="curve")
        for dx, dy in ((-92, -8), (-78, 18), (-54, 34), (64, -22), (76, 2), (56, 30)):
            ex, ey = top_x + dx * flip, 266 + dy
            mx, my = top_x + dx * 0.55 * flip, 220 + dy * 0.4
            draw.line([(top_x, 280), (mx, my), (ex, ey)], fill=palm, width=8, joint="curve")

    # Faint scanlines over the artwork.
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(0, H, 4):
        od.line((0, y, W, y), fill=(0, 0, 0, 24))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    # Badge.
    badge_draw = ImageDraw.Draw(img)
    badge_font = font("arialbd.ttf", 18)
    badge_text = "FAN-MADE  ·  UPDATED 20 DEC 2026"
    bw = badge_draw.textlength(badge_text, font=badge_font)
    badge_draw.rounded_rectangle((((W - bw) / 2) - 20, 34, ((W + bw) / 2) + 20, 78), radius=22, fill=(16, 10, 30), outline=(56, 232, 242), width=1)
    badge_draw.text((W / 2, 56), badge_text, font=badge_font, fill=(182, 244, 248), anchor="mm")

    title_font = font("ariblk.ttf", 170)
    guide_font = font("ariblk.ttf", 62)
    sub_font = font("arialbd.ttf", 33)
    info_font = font("arialbd.ttf", 20)
    url_font = font("consolab.ttf", 22)

    # Glows behind the title.
    title_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tg = ImageDraw.Draw(title_glow)
    tg.text((W / 2, 202), "GTA6", font=title_font, fill=(255, 63, 154, 210), anchor="mm", stroke_width=8, stroke_fill=(255, 63, 154, 210))
    tg.text((W / 2, 316), "GUIDE", font=guide_font, fill=(56, 232, 242, 200), anchor="mm", stroke_width=5, stroke_fill=(56, 232, 242, 200))
    title_glow = title_glow.filter(ImageFilter.GaussianBlur(22))
    img = Image.alpha_composite(img.convert("RGBA"), title_glow).convert("RGB")
    draw = ImageDraw.Draw(img)
    draw.text((W / 2, 202), "GTA6", font=title_font, fill=(255, 63, 154), anchor="mm")
    spaced_text(draw, "GUIDE", 289, guide_font, (56, 232, 242), 15)

    spaced_text(draw, "CHEAT CODE FINDER", 389, sub_font, (255, 225, 113), 6)
    spaced_text(draw, "61 CHEATS  ·  61 COPY-READY D-PAD CODES", 438, info_font, (221, 211, 240), 2)
    draw.text((W / 2, 601), "gta6.yxhtl.com", font=url_font, fill=(137, 236, 242), anchor="mm")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
