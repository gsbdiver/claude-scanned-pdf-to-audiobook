#!/usr/bin/env python3
"""grade_docs.py BOOK.md KEY_DIR [--slips "typing slips corrected.txt"] [--plan book.json] [--quiet] [--notes]

The measured grade for a volume of documents. KEY_DIR holds the blind transcriptions (p-NNN.txt, tagged format of auditor-brief-documents.md).
grade.py takes a page as one run of words; here a page holds the ends and beginnings of several documents, and the book has put headings,
summaries and opening lines between them. So every paragraph of the key is looked up in the book by itself and compared word by word, and
nothing that stands between paragraphs is counted. Heading and signature lines (@head, @sign) are not graded: they are recast on purpose.
Differences that the slips log explains are shown as "slip" and not counted. --notes grades the foot notes that are in the book as well.
Scale: A <= 0.5 wrong, missing or added words per 1,000, A- <= 1, B+ <= 2, B <= 4, C <= 10, D above.
"""
import argparse, collections, re
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("book"); ap.add_argument("key"); ap.add_argument("--slips"); ap.add_argument("--plan", help="book.json: the ends of contents entries that the headings replace are taken out of the key"); ap.add_argument("--quiet", action="store_true"); ap.add_argument("--notes", action="store_true"); a = ap.parse_args()
def clean(t):
    t = t.translate(str.maketrans("’‘“”", "''\"\"")).replace("—", "--").replace("–", "-"); t = re.sub(r"\[\[\?\s*(.*?)\]\]", r"\1", t)
    return re.sub(r"\*+", "", re.sub(r"(?m)^(?:#+ |> |<<)+|>>$", "", t))
RW = r"[a-z0-9à-ÿ]+(?:[.,][0-9]+)*"
def words(t): return re.findall(RW, clean(t).lower().replace("'", ""))
B = words(open(a.book, encoding="utf-8").read()); IX = collections.defaultdict(list)
for i in range(len(B) - 2): IX[tuple(B[i:i + 3])].append(i)
CUT = []
if a.plan:
    import json
    CUT = [re.sub(r"[^a-z0-9]", "", i["cut"].lower()) for i in json.load(open(a.plan, encoding="utf-8"))["parts"] if i.get("cut")]
def nocut(s):
    if not CUT or not re.match(r"(?:\d+|[a-z])\. ", s): return s
    k = re.sub(r"[^a-z0-9]", "", s.lower())
    for c in sorted(CUT, key=len, reverse=True):
        if c and k.endswith(c):
            n = 0; i = len(s)
            while n < len(c): i -= 1; n += bool(re.match(r"[a-z0-9]", s[i].lower()))
            return re.sub(r"^(?:\d+|[a-z])\. ", "", s[:i])
    return s
S = collections.defaultdict(list)
if a.slips:
    for l in open(a.slips, encoding="utf-8"):
        m = re.match(r"p\. (\d+): (.+) -> (.+)$", l.rstrip("\n"))
        if m:
            try: S[int(m[1])].append((words(eval(m[2])), words(eval(m[3]))))
            except Exception: pass
def fit(T, D):
    """edit distance of T inside D, start and end of D free; returns the list of differences"""
    n, m = len(T), len(D); P = [[0] * (m + 1)]
    for i in range(1, n + 1):
        r = [i] + [0] * m; q = P[-1]; x = T[i - 1]
        for j in range(1, m + 1): r[j] = min(q[j - 1] + (x != D[j - 1]), q[j] + 1, r[j - 1] + 1)
        P.append(r)
    j = min(range(m + 1), key=lambda k: P[n][k]); i = n; out = []
    while i:
        if j and P[i][j] == P[i - 1][j - 1] + (T[i - 1] != D[j - 1]):
            if T[i - 1] != D[j - 1]: out.append((i - 1, T[i - 1], D[j - 1]))
            i -= 1; j -= 1
        elif P[i][j] == P[i - 1][j] + 1: out.append((i - 1, T[i - 1], "")); i -= 1
        else: out.append((i, "", D[j - 1])); j -= 1
    return out[::-1]
W = E = X = 0; per = []
for f in sorted(Path(a.key).glob("*.txt")):
    p = int(re.findall(r"\d+", f.stem)[-1]); seg = []
    for l in f.read_text(encoding="utf-8").split("\n"):
        l = l.strip()
        if not l: continue
        m = re.match(r"@(\w+)\s*(.*)", l)
        if not m: seg.append(nocut(re.sub(r" \| page \S+$", "", l)))
        elif m[1] == "note" and a.notes: seg.append(m[2].partition("|")[2])
    w0 = e0 = 0; last = None
    for s in seg:
        T = words(s)
        if not T: continue
        V = collections.Counter()
        for i in range(len(T) - 2):
            for b in IX.get(tuple(T[i:i + 3]), ()): V[(b - i) // 12] += 1
        w0 += len(T)
        if V: k = max(V, key=lambda z: V[z] + V.get(z + 1, 0)) * 12
        elif len(T) < 4 and any(B[i:i + len(T)] == T for i in range(len(B) - len(T) + 1)): continue        # a word or two at a page edge
        elif last is not None: k = last
        else: print(f"  p{p} NOT FOUND: {s[:90]}"); e0 += len(T); continue
        D = B[max(0, k - 60):k + len(T) + 100]; d = fit(T, D); last = k + len(T)
        if len(d) > .6 * len(T) and len(T) > 3:
            print(f"  p{p} NOT FOUND ({len(T)} words): {s[:100]}"); e0 += len(T); continue
        # neighbouring differences belong together; join split and hyphenated words
        g = []
        for x in d:
            if g and x[0] - g[-1][-1][0] <= 1: g[-1].append(x)
            else: g.append([x])
        for q in g:
            u, v = [x[1] for x in q if x[1]], [x[2] for x in q if x[2]]
            if "".join(u) == "".join(v): continue
            if (q[0][0] == 0 and s is seg[0] and u and v and v[-1].endswith(u[-1])) or (q[-1][0] == len(T) - 1 and s is seg[-1] and u and v and v[0].startswith(u[0])): continue      # a word divided by the page break
            i = q[0][0]; ctx = " ".join(T[max(0, i - 4):i]); known = any((y != z) and set(u) <= set(y) | {""} and (set(v) <= set(z) | {""} or (i == 0 and u and y[:1] == u[:1] and z[:1] != u[:1])) for y, z in S[p])
            c = 0 if known else max(len(u), len(v)); e0 += c; X += known
            if not a.quiet: print(f"  p{p} {'slip corrected' if known else 'word'}: [{ctx}] page {' '.join(u)!r}, book {' '.join(v)!r}")
    W += w0; E += e0; per.append((p, w0, e0))
r = 1000 * E / max(W, 1); g = next((g for g, m in (("A", .5), ("A-", 1), ("B+", 2), ("B", 4), ("C", 10)) if r <= m), "D")
print("words and errors by page:", "; ".join(f"p{p} {w}/{e}" for p, w, e in per))
print(f"{len(per)} pages, {W} words, {E} errors = {r:.2f} per 1,000 -> {g}" + (f" (true rate below about {3000 / max(W, 1):.1f} per 1,000 at 95% confidence)" if not E else "") + f"; {X} corrected slips not counted")
