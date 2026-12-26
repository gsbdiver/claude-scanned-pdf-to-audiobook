#!/usr/bin/env python3
"""nothinglost.py BOOK.md BOOK.json -> does the voice say everything that is printed? BOOK.md is the book as it is read, BOOK.json the finished script.
  GONE    paragraphs of the book of which less than 60 percent of the word triples are spoken (tables told anew and headings with changed words show up too)
  WORDS   words that are printed and not spoken, or spoken and not printed, figures left out, each kind once and counted: a rule that swallowed or changed a word shows here
"""
import collections, difflib, json, re, sys
P = open(sys.argv[1], encoding="utf-8").read(); S = json.load(open(sys.argv[2], encoding="utf-8"))
W = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("-", " ").replace("’", "").replace("'", "")).split(); tri = lambda w: {tuple(w[i:i + 3]) for i in range(len(w) - 2)}
B, at = [], []
for n, ev in S:
    for k, v, x in ev:
        if k == "p" and x: w = W(x); B += w; at += [n] * len(w)
T = tri(B); low = 0
for i, p in enumerate(q.strip() for q in P.split("\n\n") if q.strip()):
    t = tri(W(p))
    if len(t) > 5 and len(t & T) / len(t) < .6: low += 1; print(f"GONE   {len(t & T) / len(t):.2f} #{i} {p[:140]!r}")
A = W(re.sub(r"(?m)^#+ ", "", P)); n0, m0 = len(A), len(B); C = collections.Counter(); ex = {}
NUM = set("zero oh one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion point first second third fourth fifth sixth seventh eighth ninth tenth to and".split())
fig = lambda w: re.search(r"\d", w) or w in NUM or re.fullmatch(r"[ivx]{2,}|percent|dollars?|note|end|table|figure", w)          # figures and what comes with them are checked elsewhere
A = [w for w in A if not fig(w)]; Q = [(w, n) for w, n in zip(B, at) if not fig(w)]; B = [w for w, _ in Q]; at = [n for _, n in Q]
for op, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
    if op == "equal": continue
    x, y = " ".join(A[i:j]), " ".join(B[k:l])
    if x.replace(" ", "") == y.replace(" ", ""): continue
    C[x, y] += 1; ex.setdefault((x, y), (at[min(k, len(at) - 1)], " ".join(A[max(0, i - 4):i]) + " _ " + " ".join(A[j:j + 3])))
for (x, y), c in C.most_common(): print(f"WORDS  {c}x [{x[:80]}] -> [{y[:80]}]  {ex[x, y][0]}: {ex[x, y][1]}")
print(low, "paragraphs to look at,", len(C), "kinds of difference in", sum(C.values()), "places;", n0, "words printed,", m0, "spoken")
