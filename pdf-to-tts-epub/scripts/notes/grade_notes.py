#!/usr/bin/env python3
"""grade_notes.py BOOK.md KEY_DIR [--prefix A-] [--inline] [--quiet]
grade.py for a report with footnotes of substance. The key gives the footnotes of a page after a line [[FOOTNOTES]]; the book has them moved to the
paragraph that carries the mark ([Note: ...] ... [End of note.]), so the main text and the notes are compared separately.
--inline: for a book that kept the footnotes where the page has them (they are looked up in the whole text instead)."""
import argparse, glob, os, re
from rapidfuzz.distance import Levenshtein as LV
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("book"); ap.add_argument("key"); ap.add_argument("--prefix", default=""); ap.add_argument("--inline", action="store_true"); ap.add_argument("--quiet", action="store_true"); a = ap.parse_args()
def strip(t):
    t = t.translate(str.maketrans("’‘“”", "''\"\"")).replace("—", " -- ").replace("–", "-")
    t = re.sub(r"\[\[\?\s*(.*?)\]\]", r"\1", t)
    return re.sub(r"\*+", "", re.sub(r"(?m)^(?:#+|>+|<<>?)\s*|>>$", "", t)).replace("|", " ")
def words(t): return re.findall(r"[a-z0-9]+(?:[.,][0-9]+)*", strip(t).lower().replace("'", "").replace("°", " degrees ").replace("%", " percent "))
def marks(t): return re.findall(r"[A-Za-z0-9]+(?:[.,'][A-Za-z0-9]+)*|[^\sA-Za-z0-9]", re.sub(r"\s*-{2,}\s*", " – ", re.sub(r"\.(?:\s*\.){2,}", "…", strip(t))))
def find(D, T, k=4):
    ix = {}
    for i in range(len(D) - k + 1): ix.setdefault(tuple(D[i:i + k]), []).append(i)
    A = [(i, ix[tuple(T[i:i + k])][0]) for i in range(len(T) - k + 1) if len(ix.get(tuple(T[i:i + k]), [])) == 1]
    A = max(([(x, y) for x, y in A if abs(y - x - o) < 400] for o in {y - x for x, y in A}), key=len, default=[])
    if len(A) < min(5, max(1, len(T) // 6)): return None
    return max(0, A[0][1] - A[0][0]), min(len(D), A[-1][1] + len(T) - A[-1][0])
B = open(a.book, encoding="utf-8").read(); notes = []
if a.inline: main = note = B
else:
    ps = B.split("\n\n"); keep = []; on = False
    for i, p in enumerate(ps):
        if p.startswith("[Note: "): notes.append(p[7:-1])
        elif p.startswith("[Note:] "): notes.append(p[8:]); on = True          # a note with a list
        elif on:
            if p.endswith("[End of note.]"): notes.append(p.replace("[End of note.]", "").strip()); on = False
            else: notes.append(p)
        else: keep.append(p)
    main, note = "\n\n".join(keep), "\n\n".join(x for x in notes if x)
W = E = M = F = 0
for f in sorted(glob.glob(os.path.join(a.key, a.prefix + "*.txt"))):
    k = open(f, encoding="utf-8").read(); n = os.path.basename(f)[:-4]; kt, _, kn = k.partition("[[FOOTNOTES]]"); pe = pw = 0
    for part, key, book in (("text", kt, main), ("notes", kn, note)):
        if not key.strip(): continue
        for kind, fn in (("word", words), ("mark", marks)):
            T, D = fn(key), fn(book); r = find(D, T)
            if not r: print(n, part, "NOT FOUND in the book"); bad = len(T)
            else:
                d = D[r[0]:r[1]]; bad = 0
                for o in LV.opcodes(T, d):
                    x, y = T[o.src_start:o.src_end], d[o.dest_start:o.dest_end]
                    if o.tag == "equal" or "".join(x) == "".join(y) or (kind == "mark" and "".join(x).lower() == "".join(y).lower()): continue
                    c = max(len(x), len(y)); bad += c
                    if not a.quiet and (kind == "word" or not re.search(r"\w", "".join(x + y))): print(f"  {n} {part} {kind}: [{' '.join(T[max(0, o.src_start - 4):o.src_start])}] page {' '.join(x)!r}, book {' '.join(y)!r}")
            if kind == "word": W += len(T); E += bad; pe += bad; pw += len(T)
            else: M += len(T); F += bad
    print(f"{n}: {pe} of {pw} words")
r = 1000 * E / max(W, 1); g = next((g for g, m in (("A", .5), ("A-", 1), ("B+", 2), ("B", 4), ("C", 10)) if r <= m), "D")
print(f"{E} word differences in {W} words = {r:.2f} per 1,000 -> {g}; words and marks together: {1000 * F / max(M, 1):.2f} per 1,000")
