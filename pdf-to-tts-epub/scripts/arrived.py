#!/usr/bin/env python3
"""arrived.py BOOK.md PAGES_DIR [PAGES_DIR ...] [--words]

After the pages are joined: did everything arrive in the book? The joiners report what they could not place; this looks at the finished text itself.
  SLIP    a typing slip that the proofreaders logged (typos*.jsonl: page, printed, meant, context) still stands in the book as printed. Every slip is looked up
          in its own sentence, four words on each side. (In 49 volumes with 4,009 logged slips this found 40 that had never been carried over, and two tables.)
  LOST    a slip whose sentence is in the book in neither form: foot notes left out on purpose, or a paragraph that is missing. Read them.
  TABLE   rows of a table (@table lines) with no "[Table: ...]" beside them: the join keeps only the description, so without one the table is gone.
  NOTE    a "[Note: ...]" between a colon and the quotation or list that belongs to it: the listener loses the thread; move it behind the quotation.
--words   also every short difference between the words of the pages and the words of the book, page by page (a long list: for a last look, or for one volume)
"""
import argparse, collections, difflib, glob, json, os, re, sys
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("book"); ap.add_argument("pages", nargs="+"); ap.add_argument("--words", action="store_true"); a = ap.parse_args()
raw = open(a.book, encoding="utf-8").read(); C = collections.Counter()
def nz(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("—", "--").replace("–", "-")
    return re.sub(r"\s+", " ", re.sub(r"[>*#]", " ", re.sub(r"\[(?:Note|Table|Figure|Map|Chart):", "[", s))).strip()
low = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
t = nz(raw); L = " " + low(t) + " "; seen = set()
def say(k, *x): C[k] += 1; print(f"{k:6}", *x)
def files(pat): return sorted(f for d in a.pages for f in glob.glob(os.path.join(glob.escape(d), pat)))
for f in files("typos*.jsonl"):
    for l in open(f, encoding="utf-8"):
        try: r = json.loads(l)
        except ValueError: continue
        x = r.get("printed"); y = next((r[k] for k in ("meant", "right", "corrected", "correct") if r.get(k) is not None), None); c = str(r.get("context") or "")
        if x is None or y is None or not c or (str(r.get("page")), x, c) in seen: continue
        seen.add((str(r.get("page")), x, c)); C["slips"] += 1; X, Y, Z = nz(str(x)), nz(str(y)), nz(c)
        if X not in Z: say("LOST", f"p. {r.get('page')}: the logged words are not in their own context: {x!r} | {c[:90]}"); continue
        i = Z.index(X); pre, post = Z[:i], Z[i + len(X):]; w = lambda m: (" ".join(pre.split()[-4:]) + (" " if pre.endswith(" ") else "") + m + (" " if post.startswith(" ") else "") + " ".join(post.split()[:4])).strip()
        o, n = nz(w(X)), nz(w(Y))
        if n in t or low(n) != low(o) and f" {low(n)} " in L: C["right"] += 1
        elif o in t or low(n) != low(o) and f" {low(o)} " in L: say("SLIP", f"p. {r.get('page')}: {x!r} should be {y!r} | {c[:110]}")
        else: say("LOST", f"p. {r.get('page')}: {x!r} -> {y!r} | {c[:110]}")
tab = None
for f in files("p-*.txt"):
    n = os.path.basename(f)[2:-4]; before = ""
    for l in (x.strip() for x in open(f, encoding="utf-8")):
        if not l: continue
        if l.startswith("@table"): tab = tab or [n, l[6:].strip(), before]; continue
        if tab and not l.startswith("@"):
            if not (l.startswith("[") or tab[2].startswith("[Table")): say("TABLE", f"p. {tab[0]}: no description beside the rows that begin {tab[1][:70]!r}")
            tab = None
        if not l.startswith("@"): before = l
P = [p.strip() for p in re.split(r"\n\s*\n", raw) if p.strip()]; i = 1
while i < len(P) - 1:
    j = i
    while j < len(P) and P[j].startswith("[Note"): j += 1
    if j > i and j < len(P) and P[i - 1].endswith(":") and not P[i - 1].startswith("[Note") and re.match(r"> |\(?[a-z0-9]{1,3}[.)] |[\"“]", P[j]): say("NOTE", f"...{P[i - 1][-70:]!r} | {P[i][:60]!r} | {P[j][:40]!r}")
    i = max(j, i + 1)
if a.words:
    def words(s): return re.findall(r"[A-Za-z0-9½$%']+", re.sub(r"\[\[[^\]]*\]\]|\{\d+[a-z]?\}", " ", s.replace("’", "'")))
    A, at = [], []
    for f in files("p-*.txt"): w = words(open(f, encoding="utf-8").read()); A += w; at += [os.path.basename(f)[2:-4]] * len(w)
    B = words(raw)
    for op, i, j, k, l in difflib.SequenceMatcher(None, [x.lower() for x in A], [x.lower() for x in B], autojunk=False).get_opcodes():
        if op != "equal": say("WORDS", f"p. {at[min(i, len(at) - 1)]}: {' '.join(A[max(0, i - 3):i])} [{' '.join(A[i:min(j, i + 14)])}{' ...' if j - i > 14 else ''}] -> [{' '.join(B[k:min(l, k + 14)])}{' ...' if l - k > 14 else ''}] {' '.join(A[j:j + 3])}")
print(f"{C['slips']} logged slips, {C['right']} right;", ", ".join(f"{C[k]} {k}" for k in ("SLIP", "LOST", "TABLE", "NOTE", "WORDS") if C[k]) or "nothing to look at")
