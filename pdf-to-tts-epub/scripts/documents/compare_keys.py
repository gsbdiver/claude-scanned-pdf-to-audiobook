#!/usr/bin/env python3
"""compare_keys.py CLEAN_DIR KEY_DIR [--marks]  -> every difference between two transcriptions of the same document pages.

Both are in the document format (lines that start with @tag). The body text is compared word by word (with --marks also punctuation), the
footnotes on their own, the heading and signature lines as one bag of words. Settle each difference on the picture."""
import argparse, collections, re
from pathlib import Path
from rapidfuzz.distance import Levenshtein as LV
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("clean"); ap.add_argument("key"); ap.add_argument("--marks", action="store_true"); a = ap.parse_args()
def norm(t):
    t = t.translate(str.maketrans("’‘“”", "''\"\"")).replace("—", "--").replace("–", "-")
    t = re.sub(r"\[\[\?\s*(.*?)\]\]", r"\1", t); return re.sub(r"(?m)^(?:> |<<\s*)|>>\s*$", "", re.sub(r"(?m)^> <<", "", t))
def split(t):
    b, n, h = [], [], []
    for l in norm(t).split("\n"):
        m = re.match(r"@(\w+)\s*(.*)", l)
        if not m: b.append(re.sub(r"^(?:> ?|<<)+", "", l))
        elif m[1] == "note": n.append(re.sub(r"^\S*(?: continued)?\s*\|\s*", "", m[2]))
        elif m[1] in ("head", "sign", "class", "date", "file"): h.append(m[2])
    return "\n".join(b), " ".join(n), " ".join(h)
W = lambda t: re.findall(r"[A-Za-zÀ-ÿ0-9]+(?:[.,'][A-Za-zÀ-ÿ0-9]+)*", t)
M = lambda t: re.findall(r"[A-Za-zÀ-ÿ0-9]+(?:[.,'][A-Za-zÀ-ÿ0-9]+)*|\.{3,}|--+|[^\sA-Za-zÀ-ÿ0-9]", t)
def diff(x, y, what, p):
    n = 0
    for o in LV.opcodes(x, y):
        if o.tag == "equal": continue
        u, v = x[o.src_start:o.src_end], y[o.dest_start:o.dest_end]
        if "".join(u).lower() == "".join(v).lower() and what != "marks": 
            if "".join(u) != "".join(v): print(f"  p{p} {what} (capitals): {' '.join(u)!r} / {' '.join(v)!r}")
            continue
        n += max(len(u), len(v)); print(f"  p{p} {what}: [{' '.join(x[max(0, o.src_start - 5):o.src_start])}] clean {' '.join(u)!r}, key {' '.join(v)!r} [{' '.join(x[o.src_end:o.src_end + 3])}]")
    return n
tw = te = 0
for f in sorted(Path(a.key).glob("p-*.txt")):
    p = f.stem[2:]; c = split((Path(a.clean) / f.name).read_text(encoding="utf-8")); k = split(f.read_text(encoding="utf-8")); fn = M if a.marks else W
    e = diff(fn(c[0]), fn(k[0]), "text", p); diff(fn(c[1]), fn(k[1]), "note", p); tw += len(W(c[0])); te += e
    x, y = collections.Counter(w.lower() for w in W(c[2])), collections.Counter(w.lower() for w in W(k[2])); d = [(w, n) for w, n in (x - y).items()], [(w, n) for w, n in (y - x).items()]
    if d[0] or d[1]: print(f"  p{p} heading/signature words only in clean {dict(d[0])}, only in key {dict(d[1])}")
print(f"{tw} words of text compared, {te} differ")
