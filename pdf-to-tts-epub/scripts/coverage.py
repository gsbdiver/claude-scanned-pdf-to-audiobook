#!/usr/bin/env python3
"""coverage.py BOOK.md WORKSPACE_or_SCAN.pdf --pages 7-86,97-143

Is every page of the scan in the book? Looks for the wording of each page (Tesseract's reading in WORKSPACE/tsv, or the PDF's own text
layer) in the finished text and lists the pages that are not there. A dropped page leaves a smooth join and no wrong word, so
no other check sees it: the June 2026 copy of IV.C.7.a had lost four whole pages and still passed every gate.
Pages that became a summary (tables, charts, maps) show up too: tick those off by hand. The rest must be explained.
"""
import argparse, csv, os, re, subprocess
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("book"); ap.add_argument("source"); ap.add_argument("--pages", required=True); ap.add_argument("--least", type=float, default=.4, help="flag a page that has less than this part of what the middle page of the book has"); a = ap.parse_args()
def runs(s): w = re.findall(r"[a-z0-9]+", s.lower()); return {tuple(w[i:i + 4]) for i in range(len(w) - 3)}
P = []
for part in a.pages.split(","):
    x, _, y = part.partition("-"); P += range(int(x), int(y or x) + 1)
if os.path.isdir(a.source):
    def page(p):
        f = next((f for f in (f"{a.source}/tsv/p-{p:03d}.tsv", f"{a.source}/tsv/p-{p}.tsv") if os.path.exists(f)), None)
        return " ".join(r["text"] for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE) if (r["text"] or "").strip()) if f else ""
else:
    T = subprocess.run(["pdftotext", "-layout", a.source, "-"], capture_output=True, text=True, errors="replace").stdout.split("\f"); page = lambda p: T[p - 1] if p <= len(T) else ""
B = runs(open(a.book, encoding="utf-8").read()); S = {}; blank = []
for p in P:
    w = runs(page(p))
    if len(w) < 30: blank.append(p); continue
    S[p] = len(w & B) / len(w)
m = sorted(S.values())[len(S) // 2] if S else 0; low = [(p, s) for p, s in S.items() if s < a.least * m]      # a poor machine reading finds less on every page
print(f"{len(P)} pages checked (the middle page: {100 * m:.0f}% of its wording found), {len(low)} not found in the book" + (":" if low else ""))
for p, s in low: print(f"  page {p}: {100 * s:.0f}% of its wording found")
if blank: print("hardly any text read on pages", *blank, "- look at them")
