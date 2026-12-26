#!/usr/bin/env python3
"""fixlayer.py IN.txt OUT.txt -- repair an embedded-text-layer extraction.

These NND scans carry a text layer that is instant to extract (pdftotext) but
corrupted in two systematic ways: (1) spurious mid-word spaces ("cours e",
"Fr ench", "1956 ,") and (2) sporadic 'w' rendered as vl/vr/vT/v ("vlith"->with).
Both are dictionary-correctable. We (a) strip boilerplate, (b) fix space-before-
punctuation, (c) dict-guided despace, (d) dict-validated single-substitution
fuzzy repair of the w-family. Only changes that yield a real word are applied,
and only when unambiguous, so we never invent a word."""
import re, sys
from lexicon import known

BOILER = re.compile(r"Declassified per Executive Order|NND Project Number|"
                    r"^\s*TOP SECRET.*$|^\s*SECRET\s*$|^\s*Sensitive\s*$|^\s*CONFIDENTIAL\s*$")

SUBS = [("vl","w"),("vr","w"),("vT","w"),("vv","w"),("lv","w"),("rv","w"),
        ("v","w"),("vm","wn"),("Vl","W"),("Vr","W"),("VT","W"),("vrr","w")]

def fuzzy(w):
    if known(w) or len(w) < 3: return w
    cands = set()
    for a,b in SUBS:
        s = 0
        while True:
            i = w.find(a, s)
            if i < 0: break
            cands.add(w[:i] + b + w[i+len(a):]); s = i + 1
    good = {c for c in cands if known(c)}
    return good.pop() if len(good) == 1 else w

def despace_line(line):
    # split keeping alphabetic words at odd indices
    parts = re.split(r"([A-Za-z]+)", line)
    # indices of word parts
    wi = [k for k in range(1, len(parts), 2)]
    changed = True
    while changed:
        changed = False
        for n in range(len(wi)-1):
            i, j = wi[n], wi[n+1]
            if i is None or j is None: continue
            sep = "".join(parts[i+1:j])
            if sep != " ":  # only merge across a single plain space
                continue
            a, b = parts[i], parts[j]
            if not a or not b: continue
            if re.match(r"[A-Z][a-z]", b):   # 3.1: keep "Da Nang", "Viet Cong" as written
                continue
            if known(a+b) and not (known(a) and known(b)):
                parts[i] = a + b; parts[i+1] = ""; parts[j] = ""
                wi[n+1] = i  # j now empty; keep position pointer
                changed = True
    return "".join(parts)

def main():
    txt = open(sys.argv[1], encoding="utf-8").read()
    out = []
    for line in txt.split("\n"):
        if BOILER.search(line): continue
        line = re.sub(r"\s+([,.;:!?)\]])", r"\1", line)   # space before punctuation
        line = re.sub(r"([(\[])\s+", r"\1", line)          # space after opener
        line = despace_line(line)
        line = re.sub(r"\b[A-Za-z][A-Za-z']*[A-Za-z]\b",
                      lambda m: fuzzy(m.group(0)), line)
        out.append(line)
    open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out))

if __name__ == "__main__":
    main()
