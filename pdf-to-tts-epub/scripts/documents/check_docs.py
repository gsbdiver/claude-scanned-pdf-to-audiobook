#!/usr/bin/env python3
"""check_docs.py WORKSPACE [--pages 13-15,17-28] [--scripts SKILL/scripts]

check_pages.py for pages written in the document format (lines tagged @head, @note, @left ...). Compares the words of each proofread
page with both machine readings (Tesseract in tsv/, the PDF's own text layer in layer/) and lists, for looking at on the picture:
  1. pages without a file, unread words, page joins that do not fit, unknown tags;
  2. BOTH     places where the two machines agree with each other and not with the proofreader (where an invention could hide);
  3. OTHER    places where one machine agrees with the proofreader and the other reads a different real word (of/or, now/not, our/own);
  4. NEITHER  words no machine read (common on photostats: a page full of them needs a second blind reading);
  5. FIGURES  figures in the text that no machine read on that page;
  6. MISSING  runs of three words or more that both machines read and the page file does not have.
"""
import argparse, csv, difflib, re, sys
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("--pages"); ap.add_argument("--scripts", default=str(Path(__file__).resolve().parent.parent)); ap.add_argument("--clean", default="clean"); a = ap.parse_args()
sys.path.insert(0, a.scripts); from lexicon import known
W = Path(a.ws); TAGS = {"new", "file", "class", "head", "date", "sign", "note", "omit", "rule", "left", "hand"}
def ranges(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
have = sorted(int(f.stem[2:]) for f in (W / a.clean).glob("p-*.txt")); want = list(ranges(a.pages)) if a.pages else have
def words(t): return re.findall(r"[a-z0-9]+", t.lower().replace("’", "'").replace("'", "").replace("é", "e").replace("è", "e").replace("à", "a").replace("ç", "c"))
def unhy(t): return re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t)
def tess(p):
    out = []; key = None
    for r in csv.DictReader(open(W / "tsv" / f"p-{p:03d}.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if not (r["text"] or "").strip(): continue
        k = (r["block_num"], r["par_num"], r["line_num"]); out.append(("\n" if k != key else " ") + r["text"]); key = k
    return unhy("".join(out))
def split(raw):
    body, tags = [], []
    for l in raw.split("\n"):
        m = re.match(r"@(\w+)\s*(.*)", l)
        (tags.append((m[1], m[2])) if m else body.append(l))
    return "\n".join(body), tags
def align(C, D):
    m = [None] * len(C)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, C, D, autojunk=False).get_opcodes():
        if op == "equal":
            for i in range(i1, i2): m[i] = C[i]
        elif op == "replace":
            if "".join(C[i1:i2]) == "".join(D[j1:j2]):
                for i in range(i1, i2): m[i] = C[i]
            elif i2 - i1 == j2 - j1:
                for i, j in zip(range(i1, i2), range(j1, j2)): m[i] = D[j]
            else:
                for i in range(i1, i2): m[i] = "~" + " ".join(D[j1:j2])[:60]
    return m
print("no proofread file:", [p for p in want if p not in have] or "none"); prev = None; both, other, neither, figs, miss, share = [], [], [], [], [], []
for p in [q for q in want if q in have]:
    raw = (W / a.clean / f"p-{p:03d}.txt").read_text(encoding="utf-8").strip(); body, tags = split(raw)
    for t, _ in tags:
        if t not in TAGS: print("unknown tag on page", p, "@" + t)
    for m in re.finditer(r"\[\[.*?\]\]", raw): print("unread, page", p, m[0])
    ps = [x for x in re.split(r"\n\s*\n", body) if x.strip()]
    s = bool(ps) and ps[0].lstrip("> ").lstrip().startswith("<<") or bool(ps) and ps[0].startswith("<<"); e = bool(ps) and ps[-1].rstrip().endswith(">>")
    if prev and prev[0] == p - 1 and prev[1] != s: print(f"join mismatch between pages {p - 1} and {p}")
    if s and not (prev and prev[0] == p - 1): print(f"page {p} starts in mid-paragraph, but the page before is not there")
    prev = (p, e)
    C = words(body); T = words(tess(p)); L = words(unhy((W / "layer" / f"p-{p:03d}.txt").read_text(encoding="utf-8", errors="ignore"))); mt, ml = align(C, T), align(C, L); n = 0
    for i, c in enumerate(C):
        t, l = mt[i], ml[i]; ctx = " ".join(C[max(0, i - 4):i]) + " [" + c + "] " + " ".join(C[i + 1:i + 4])
        if t == c or l == c:
            n += 1; o = l if t == c else t
            if o and o != c and not o.startswith("~") and known(o) and len(o) > 1 and known(c): other.append((p, ctx, o))
        elif t and t == l: both.append((p, ctx, t))
        elif c.isdigit() or len(c) > 0: neither.append((p, ctx, t, l))
    share.append((p, len(C), n / max(1, len(C))))
    S = set(re.findall(r"\d+", " ".join(T + L)))
    for m in re.finditer(r"\d[\d,.]*\d|\d", body):
        if not all(x in S for x in re.findall(r"\d+", m[0])): figs.append((p, m[0], body[max(0, m.start() - 40):m.end() + 25].replace("\n", " ")))
    A = words(re.sub(r"@\w+ ", " ", raw)); R = {tuple(A[i:i + 3]) for i in range(len(A) - 2)}; LR = {tuple(L[i:i + 3]) for i in range(len(L) - 2)}
    run = []
    for i in range(len(T) - 2):
        g = tuple(T[i:i + 3])
        if g in LR and g not in R and not re.search(r"declassified|executive|nnd|project|nwd|2011|13526", " ".join(g)): run.append(i)
        elif run: miss.append((p, " ".join(T[run[0]:run[-1] + 3]))); run = []
    if run: miss.append((p, " ".join(T[run[0]:run[-1] + 3])))
for name, X in (("BOTH", both), ("OTHER", other), ("FIGURES", figs), ("MISSING", miss)):
    print(f"\n== {name}: {len(X)}"); [print("  p%d | " % x[0] + " | ".join(str(y) for y in x[1:])) for x in X]
print(f"\n== NEITHER: {len(neither)} words"); 
for p, n, s in share:
    k = [x for x in neither if x[0] == p]
    if k: print(f"  p{p}: {len(k)} of {n} words" + ("  <- second blind reading advised" if len(k) > .08 * n else "") + (": " + "; ".join(re.search(r"\[(.*?)\]", x[1])[1] for x in k) if len(k) < 40 else ""))
