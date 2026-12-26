#!/usr/bin/env python3
"""cover.py OUT.jpg "SERIES" "NUMBER" "TITLE" "SUBTITLE" [--serif FONT.ttf] [--mono FONT.ttf] -> a plain square cover, so volumes are told apart in the player

Needs Pillow. Any serif and monospaced TrueType fonts do (Fraunces and JetBrains Mono are free, from the google/fonts repository).
"""
import argparse
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for n in ("out", "series", "number", "title", "subtitle"): ap.add_argument(n)
ap.add_argument("--serif"); ap.add_argument("--mono"); a = ap.parse_args(); W = 1400; PAPER, INK, RED = "#FBF8F1", "#2B2B28", "#7C3048"
def font(p, s, w=None):
    f = ImageFont.truetype(p, s) if p else ImageFont.load_default(s)
    if w:
        try: f.set_variation_by_axes([{b"Weight": w, b"Optical Size": 144}.get(x["name"], x["default"]) for x in f.get_variation_axes()])
        except Exception: pass
    return f
im = Image.new("RGB", (W, W), PAPER); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 210), fill=RED); d.text((90, 105), a.series, font=font(a.mono, 50, 500), fill=PAPER, anchor="lm")
s = 270
while d.textlength(a.number, font=font(a.serif, s, 600)) > W - 180: s -= 10
d.text((84, 300), a.number, font=font(a.serif, s, 600), fill=RED)
f = font(a.serif, 104, 500); y = 690; line = ""
for w in a.title.split() + [None]:
    if w is None or d.textlength((line + " " + w).strip(), font=f) > W - 180: d.text((90, y), line, font=f, fill=INK); y += 124; line = w or ""
    else: line = (line + " " + w).strip()
d.line((90, 1195, W - 90, 1195), fill=RED, width=4); d.text((90, 1265), a.subtitle, font=font(a.mono, 46, 500), fill=INK, anchor="lm"); im.save(a.out, quality=92)
