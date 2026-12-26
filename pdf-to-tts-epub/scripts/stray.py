#!/usr/bin/env python3
"""stray.py BOOK.md -- marks a voice would stumble on or that betray a misread: odd symbols, floating or mid-word punctuation,
split hyphens, lone capitals, doubled words, numbers in brackets that may point to a list of sources, unbalanced brackets, quotation marks that never close. Advisory: read the list."""
import re, sys
t = open(sys.argv[1], encoding="utf-8").read(); OK = re.compile(r"i\.e|e\.g|n\.m|a\.m|p\.m|Mc[A-Z]|De[A-Z]|Mac[A-Z]")
P = [r"[^\w\s.,;:'\"()\-?!$%&/\[\]#°*“”½¼éè>…]", r"\s[.,;:](?![.\d])", r"[a-z][.,;:][a-z]", r"[a-z]\. [a-z]", r"\s-(?=\w)", r"\w-\s(?!and\b|or\b|to\b)", r"[‘’](?=\s)|(?<=\s)[‘’]", r"(?<!\.)\.\.(?!\.)",
     r"\s/|/\s", r"\b(\w+) \1\b", r"''|\"\"|,,|\. ,|, \.|\.-|-\.|,\.|:,|;,", r"\b\d+[a-zA-Z]{2,}\b(?<!th)(?<!st)(?<!nd)(?<!rd)(?<!NM)(?<!mm)", r", [A-Z][a-z]+ (?:was|were|had|is|are)\b", r"(?<=\w) ?[(\[]\d{1,3}(?:\s*[,;–-]\s*\d{1,3})*[)\]](?=[.,;:])",
     r"\b(?:tc|cf|cr|ard|ia|bc|hac|vas|vith|vere|tne|tke|tbe|aad|aud|ot|ta|cn|ir|ig|wes|nct|oi|ina|ana)\b"]
seen = set(); n = 0
for p in P:
    for m in re.finditer(p, t):
        s = t[max(0, m.start() - 30):m.end() + 30].replace("\n", "¶")
        if OK.search(t[max(0, m.start() - 3):m.end() + 3]) or s in seen: continue
        seen.add(s); n += 1; print("  ", s)
Q = t.split("\n\n")
for i, p in enumerate(Q):
    if p.count("(") != p.count(")") or p.count("[") != p.count("]"): n += 1; print("   brackets:", p[:70].replace("\n", " "))
    if p.count('"') % 2 and not (i + 1 < len(Q) and re.match(r'(?:> )?"', Q[i + 1])): n += 1; print("   quotation marks:", p[:60].replace("\n", " "), "...", p[-50:])
print(n, "to look at")
