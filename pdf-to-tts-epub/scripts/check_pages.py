#!/usr/bin/env python3
"""check_pages.py WORKSPACE [--pages 7-86,97-143]

Red-team check of the proofread pages (WORKSPACE/clean/p-NNN.txt) against both machine readings.
Lists: pages with no proofread file; words the proofreader could not read ([[? ]]); page joins whose << and >> do not
match; and every place where the proofreader changed a word that BOTH machines read the same way, or added words neither
saw. Those are the only places where a proofreader could have invented something, so look at each on the page image.
Then every figure on a proofread page that neither machine read on that page: check each digit by digit.
"""
import argparse, csv, difflib, glob, re
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("--pages"); a = ap.parse_args(); W = Path(a.ws)
def ranges(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
def words(t): return re.findall(r"[a-z0-9]+", re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t.lower().replace("’", "'")).replace("'", ""))
have = {int(f[-7:-4]) for f in glob.glob(str(W / "clean" / "p-*.txt"))}
want = list(ranges(a.pages)) if a.pages else sorted(have)
print("no proofread file:", [p for p in want if p not in have] or "none")
tot = chg = 0; out = []; prev = None
for p in sorted(set(want) & have):
    raw = (W / "clean" / f"p-{p:03d}.txt").read_text(encoding="utf-8").strip()
    for m in re.finditer(r"\[\[\?.*?\]\]", raw): print("unread word, page", p, m[0])
    ps = [x for x in re.split(r"\n\s*\n", raw) if x.strip()]
    if ps:
        starts = ps[0].startswith("<<")
        if prev and prev[0] == p - 1 and prev[1] != starts: print(f"join mismatch between pages {p-1} and {p}")
        body = [x for x in ps if not x.lstrip().startswith("[[NOTE:")]; prev = (p, bool(body) and body[-1].rstrip().endswith(">>"))
    c = words(re.sub(r"(?m)^\[\[SUMMARY.*?\]\]$", "", raw)); tot += len(c)
    d = words((W / "draft" / f"p-{p:03d}.txt").read_text(encoding="utf-8")); L = set(words((W / "layer" / f"p-{p:03d}.txt").read_text(encoding="utf-8", errors="ignore")))
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, d, c, autojunk=False).get_opcodes():
        x, y = d[i1:i2], c[j1:j2]
        if op == "equal" or "".join(x) == "".join(y): continue
        if op == "delete" and all(re.fullmatch(r"\d{1,3}[a-z]?|top|secret|sensitive|declassified|per|executive|order|section|nnd|project|number|by|nwd|date|[a-z]{1,3}|\d{4,5}", w) for w in x): continue
        chg += 1
        both = x and all(w in L and len(w) > 2 for w in x)
        added = y and not x and any(len(w) > 3 and w not in L for w in y)
        if both or added or len(x) > 4 or len(y) > 4: out.append((p, " ".join(d[max(0, i1 - 3):i1]), " ".join(x)[:140], " ".join(y)[:140]))
FIG = r"\d[\d,.]*\d|\d"; nf = 0; odd = []
for p in sorted(set(want) & have):
    c = re.sub(r"\[\[SUMMARY.*?\]\]", "", (W / "clean" / f"p-{p:03d}.txt").read_text(encoding="utf-8"), flags=re.S)
    seen = " ".join((r["text"] or "") for r in csv.DictReader(open(W / "tsv" / f"p-{p:03d}.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)) + " " + (W / "layer" / f"p-{p:03d}.txt").read_text(encoding="utf-8", errors="ignore")
    S = {x.replace(",", "").strip(".") for x in re.findall(FIG, seen)}
    for m in re.finditer(FIG, c):
        nf += 1
        if m[0].replace(",", "").strip(".") not in S: odd.append((p, m[0], c[max(0, m.start() - 35):m.end() + 25].replace("\n", " ")))
print(f"{nf} figures; {len(odd)} that neither machine read on the page"); [print(f"  p{p} | {x} | {c}") for p, x, c in odd]
print(f"{tot} words; {chg} changed from the draft; {len(out)} to look at on the image")
for p, ctx, x, y in out: print(f"  p{p} | {ctx} | machines: {x} | proofread: {y}")
