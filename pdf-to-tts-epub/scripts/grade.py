#!/usr/bin/env python3
"""grade.py BOOK.md KEY_DIR [--prefix V2-]    or    grade.py "clean/p-%s.txt" KEY_DIR

The measured grade. KEY_DIR holds the blind transcriptions of the audit pages (one .txt per page, made from the page images
by someone who has not seen any other version). Each page is found in the book by its own wording and compared word by word
and mark by mark. Prints every difference: settle each one on the page image before counting it, because the key can be
wrong too and a corrected typist's slip is not an error. Needs rapidfuzz (pip install rapidfuzz).

Scale, wrong/missing/added words per 1,000:  A <= 0.5   A- <= 1   B+ <= 2   B <= 4   C <= 10   D above 10
With no error in N words the true rate is below about 3000/N per 1,000 (95% confidence), so audit at least 10 pages.
"""
import argparse, glob, os, re
from rapidfuzz.distance import Levenshtein as LV
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("book"); ap.add_argument("key"); ap.add_argument("--prefix", default=""); ap.add_argument("--quiet", action="store_true"); a = ap.parse_args()
def strip(t):
    t = t.translate(str.maketrans("’‘“”", "''\"\"")).replace("—", " -- ").replace("–", "-")
    t = re.sub(r"\[\[SUMMARY.*?\]\]", "", t, flags=re.S); t = re.sub(r"\[\[/?(?:END )?TABLE\]\]|\[\[NOTE:|\]\]", "", t)
    return re.sub(r"\*+", "", re.sub(r"(?m)^(?:#+|>+|<<>?)\s*|>>$", "", t)).replace("|", " ")
def words(t): return re.findall(r"[a-z0-9]+(?:[.,][0-9]+)*", strip(t).lower().replace("'", "").replace("°", " degrees ").replace("%", " percent "))
def marks(t): return re.findall(r"[A-Za-z0-9]+(?:[.,'][A-Za-z0-9]+)*|[^\sA-Za-z0-9]", re.sub(r"\s*-{2,}\s*", " – ", re.sub(r"\.(?:\s*\.){2,}", "…", strip(t))))
def find(D, T):
    ix = {}
    for i in range(len(D) - 3): ix.setdefault(tuple(D[i:i + 4]), []).append(i)
    A = [(i, ix[tuple(T[i:i + 4])][0]) for i in range(len(T) - 3) if len(ix.get(tuple(T[i:i + 4]), [])) == 1]
    A = max(([(x, y) for x, y in A if abs(y - x - o) < 400] for o in {y - x for x, y in A}), key=len, default=[])      # the place most of its wording points to
    if len(A) < 5: return None
    return max(0, A[0][1] - A[0][0]), min(len(D), A[-1][1] + len(T) - A[-1][0])
one = "%" in a.book; B = None if one else open(a.book, encoding="utf-8").read(); BW, BM = (None, None) if one else (words(B), marks(B)); W = E = M = F = 0
for f in sorted(glob.glob(os.path.join(a.key, a.prefix + "*.txt"))):
    k = open(f, encoding="utf-8").read(); n = os.path.basename(f)[:-4]; pg = re.findall(r"\d+", n)[-1]; row = []
    for kind, fn, D in (("word", words, BW), ("mark", marks, BM)):
        T = fn(k)
        if one: d = fn(open(a.book % pg, encoding="utf-8").read())
        else:
            r = find(D, T)
            if not r: print(n, "NOT FOUND in the book (dropped page?)"); row.append((kind, len(T), len(T))); continue
            d = D[r[0]:r[1]]
        bad = 0
        for o in LV.opcodes(T, d):
            x, y = T[o.src_start:o.src_end], d[o.dest_start:o.dest_end]
            if o.tag == "equal" or "".join(x) == "".join(y): continue
            c = max(len(x), len(y)); bad += c
            if not a.quiet and (kind == "word" or not re.search(r"\w", "".join(x + y))): print(f"  {n} {kind}: [{' '.join(T[max(0, o.src_start - 4):o.src_start])}] page {' '.join(x)!r}, book {' '.join(y)!r}")
        row.append((kind, bad, len(T)))
    W += row[0][2]; E += row[0][1]; M += row[1][2]; F += row[1][1]
r = 1000 * E / max(W, 1); g = next((g for g, m in (("A", .5), ("A-", 1), ("B+", 2), ("B", 4), ("C", 10)) if r <= m), "D")
print(f"{E} word errors in {W} words = {r:.2f} per 1,000 -> {g}" + (f" (true rate below about {3000 / W:.1f} per 1,000 at 95% confidence)" if not E else "") + f"; words and marks together: {1000 * F / max(M, 1):.2f} per 1,000")
