#!/usr/bin/env python3
"""crop_lines.py WORKSPACE OUT.jpg PAGE:"a few words" [PAGE:"words" ...] -- stacks the typed lines that hold those words,
so a doubtful reading can be settled by looking, many at a time."""
import csv, re, sys
from PIL import Image, ImageDraw
ws, out = sys.argv[1:3]; N = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); tiles = []
for a in sys.argv[3:]:
    p, q = a.split(":", 1); q = [N(x) for x in q.split() if N(x)]; k = f"p-{int(p):03d}"
    R = [r for r in csv.DictReader(open(f"{ws}/tsv/{k}.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE) if N(r["text"] or "")]
    T = [N(r["text"]) for r in R]; i = next((i for i in range(len(T) - len(q) + 1) if T[i:i + len(q)] == q), None)
    if i is None: print("not found:", a); continue
    im = Image.open(f"{ws}/png/{k}.png").convert("L"); y = int(R[i]["top"]); tiles.append((a, im.crop((130, max(0, y - 22), im.width - 90, y + 95))))
if tiles:
    W = 1500; s = Image.new("L", (W, sum(int(c.height * W / c.width) + 16 for _, c in tiles)), 255); y = 0; d = ImageDraw.Draw(s)
    for n, c in tiles:
        d.text((3, y + 2), n, fill=0); y += 16; c = c.resize((W, int(c.height * W / c.width)), Image.LANCZOS); s.paste(c, (0, y)); y += c.height
    s.save(out, quality=80); print("wrote", out, s.size)
