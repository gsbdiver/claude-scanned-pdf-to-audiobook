#!/usr/bin/env python3
"""crop_type.py WORKSPACE [--pages 4,6-11,13-89] [--width 1500] [--band 1050] [--overlap 110]

Better page pictures for photostats and small print. prep_pages.py cuts the whole sheet into two halves, so on a photostat of a
printed page, where the type fills half the sheet, the letters come out small. This finds the block of type on each page (from
Tesseract's word boxes in WORKSPACE/tsv), cuts to it, enlarges it to WIDTH pixels and splits it into overlapping bands:
  WORKSPACE/zoom/pNNN-1.jpg, pNNN-2.jpg, ...      top to bottom, each overlapping the last by about two lines
Stamps and notes in the margins may be cut off; img/pNNNa.jpg and b.jpg still show the whole sheet.
"""
import argparse, csv, statistics as st
from pathlib import Path
from PIL import Image, ImageOps
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("--pages"); ap.add_argument("--width", type=int, default=1500); ap.add_argument("--band", type=int, default=1050); ap.add_argument("--overlap", type=int, default=120)
a = ap.parse_args(); W = Path(a.ws); (W / "zoom").mkdir(exist_ok=True)
def ranges(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
P = list(ranges(a.pages)) if a.pages else sorted(int(f.stem[2:]) for f in (W / "png").glob("p-*.png"))
for p in P:
    png = W / "png" / f"p-{p:03d}.png"; im = Image.open(png).convert("L"); w, h = im.size
    R = []
    for r in csv.DictReader(open(W / "tsv" / f"p-{p:03d}.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        t = (r["text"] or "").strip()
        if len(t) < 2 or not any(c.isalpha() for c in t) or float(r["conf"]) < 35: continue
        x, y, ww, hh = (int(r[k]) for k in ("left", "top", "width", "height"))
        if y < .065 * h or hh > 120 or hh < 12: continue
        R.append((x, y, x + ww, y + hh))
    if len(R) < 8: print(p, "hardly any type found: whole sheet used"); box = (int(w * .04), int(h * .06), int(w * .97), int(h * .97))
    else:
        L = sorted(r[0] for r in R); X = sorted(r[2] for r in R); k = len(R) // 150
        x0, x1 = L[min(k, len(L) - 1)], X[-1 - min(k, len(X) - 1)]
        y0, y1 = min(r[1] for r in R), max(r[3] for r in R)
        m = 115; box = (max(0, x0 - m), max(int(.055 * h), y0 - m), min(w, x1 + m), min(h, y1 + m))
    c = im.crop(box); c = ImageOps.autocontrast(c, cutoff=(1, 1)); s = a.width / c.width; c = c.resize((a.width, int(c.height * s)), Image.LANCZOS)
    n = 1; y = 0
    while True:
        e = min(c.height, y + a.band)
        if c.height - e < a.band * .18: e = c.height
        c.crop((0, y, a.width, e)).save(W / "zoom" / f"p{p:03d}-{n}.jpg", quality=88)
        if e >= c.height: break
        y = e - a.overlap; n += 1
    print(p, "bands", n, "scale %.2f" % s, end="; ")
print()
