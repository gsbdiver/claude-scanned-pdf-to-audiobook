#!/usr/bin/env python3
"""disagree.py BOOK.md WORKSPACE PAGES [--start "## I. "] [--end "## II. "]

A cheap second look at a book that was NOT proofread page by page: compares its words with both machine readings of the same
pages (run prep_pages.py first) and lists only what could be wrong:
  1. words neither reading supports;   2. words where one reading has a different real word or number;
  3. runs of words the scan has and the book does not.
Settle each on the image with crop_lines.py. Needs rapidfuzz.
"""
import argparse, csv, re, sys
from pathlib import Path
from rapidfuzz.distance import Levenshtein as LV
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lexicon import known
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("book"); ap.add_argument("ws"); ap.add_argument("pages"); ap.add_argument("--start"); ap.add_argument("--end"); a = ap.parse_args(); W = Path(a.ws)
N = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); CUT = r"--+|\.{3,}|(?<=\w)/(?=\w)|(?<=\w)-(?=\w)"
BAN = set("top secret sensitive declassified per executive order section nnd project number by nwd date topsecretsensitive topsecret".split())
def ranges(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
t = Path(a.book).read_text(encoding="utf-8"); i = t.index(a.start) if a.start else 0; j = t.index(a.end, i + 1) if a.end else len(t)
D = [N(w) for w in re.findall(r"\S+", re.sub(CUT, " ", t[i:j])) if N(w)]; T, L = [], []
for p in ranges(a.pages):
    ws = []
    for r in csv.DictReader(open(W / "tsv" / f"p-{p:03d}.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        x = (r["text"] or "").strip()
        if not x or not r["top"].isdigit(): continue
        parts = [N(y) for y in re.split(r"--+|\.{3,}|/|-(?=\w)", x) if N(y)]
        ws += [[y, p, False] for y in parts]
        if x.endswith("-") and ws: ws[-1][2] = True
    k = 0
    while k < len(ws):
        if ws[k][2] and k + 1 < len(ws): T.append((ws[k][0] + ws[k + 1][0], p)); k += 2
        else: T.append((ws[k][0], p)); k += 1
    y = (W / "layer" / f"p-{p:03d}.txt").read_text(encoding="utf-8", errors="ignore")
    L += [(N(x), p) for x in re.findall(r"\S+", re.sub(CUT, " ", re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", y))) if N(x)]
def align(A):
    m, extra = {}, []
    for o in LV.opcodes(D, [x[0] for x in A]):
        if o.tag == "equal": m.update({u: (True, v) for u, v in zip(range(o.src_start, o.src_end), range(o.dest_start, o.dest_end))})
        elif o.tag == "replace": m.update({u: (False, v) for u, v in zip(range(o.src_start, o.src_end), range(o.dest_start, o.dest_end))})
        else:
            if o.tag == "insert": extra.append((o.src_start, o.dest_start, o.dest_end))
    return m, extra
mt, gap = align(T); ml, _ = align(L); real = lambda w: bool(re.fullmatch(r"\d+", w)) or (len(w) > 1 and known(w)); A, B = [], []
for u, w in enumerate(D):
    x, y = mt.get(u), ml.get(u)
    if x and x[0] and y and y[0]: continue
    tx, ty = (T[x[1]][0] if x else ""), (L[y[1]][0] if y else ""); pg = T[x[1]][1] if x else (L[y[1]][1] if y else 0); c = " ".join(D[max(0, u - 4):u])
    if not (x and x[0]) and not (y and y[0]):
        if tx and not (len(tx) > 3 and (w.startswith(tx) or tx.startswith(w))): A.append((pg, c, w, tx, ty))
    else:
        o = ty if x and x[0] else tx
        if o and o not in BAN and real(o) and not (w.endswith(o) or w.startswith(o) or o.startswith(w)): B.append((pg, c, w, o))
print(len(D), "words"); print(f"\n1. neither reading supports ({len(A)})"); [print(f"  p{p} | {c} | book {w} | read {x} / {y}") for p, c, w, x, y in A]
print(f"\n2. another real word in one reading ({len(B)})"); [print(f"  p{p} | {c} | book {w} | other {o}") for p, c, w, o in B]
print("\n3. in the scan, not in the book")
for u, x, y in gap:
    w = [T[k][0] for k in range(x, y)]; rest = [q for q in w if q not in BAN and known(q) and len(q) > 2]
    if len(rest) >= 2 or (len(rest) == 1 and len(rest[0]) > 5): print(f"  p{T[x][1]} | {' '.join(D[max(0, u - 4):u])} | + {' '.join(w)[:240]}")
