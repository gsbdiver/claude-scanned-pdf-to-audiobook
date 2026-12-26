#!/usr/bin/env python3
"""fuzzfix.py MD -- auto-repair systematic Tesseract confusions in unknown tokens.
For each token NOT already a real word, try single-position character substitutions
from the common Tesseract confusion set; apply only if EXACTLY ONE candidate is a
real dictionary word (unambiguous). Known words are never touched, and since 3.1 neither is
any token that starts with a capital (names; sentence-start typos go to the spell-gate)."""
import re, sys
from lexicon import known

CONF = [("e","a"),("a","e"),("n","m"),("m","n"),("e","o"),("o","e"),("i","l"),("l","i"),("c","e"),("e","c"),
        ("u","n"),("n","u"),("rn","m"),("m","rn"),("v","w"),("ii","n"),("t","f"),("f","t"),
        ("h","b"),("b","h"),("g","s"),("s","g"),("r","t"),("cl","d"),("li","h"),("nn","m"),
        ("v","p"),("p","v"),("d","cl"),("t","l"),("l","t"),
        # text-layer 'w' family: typewriter w digitized as vl/vr/vT/lv/rv/vv
        ("vl","w"),("vr","w"),("vT","w"),("lv","w"),("rv","w"),("vv","w"),("vm","wn"),
        ("ii","u"),("ru","m"),("iu","m"),("ru","n")]

def suggest(w):
    """The one dictionary word a single systematic confusion away from w, or None."""
    if known(w) or len(w) < 3: return None
    cands = set()
    for a, b in CONF:
        i = 0
        while True:
            j = w.find(a, i)
            if j < 0: break
            cands.add(w[:j] + b + w[j+len(a):]); i = j + 1
    good = {c for c in cands if known(c)}
    return good.pop() if len(good) == 1 else None

def fix(w):
    if not w or w[0].isupper(): return w   # 3.1: never rewrite a name (LaRue -> LaRne, Harkins -> Harking)
    return suggest(w) or w

if __name__ == "__main__":
    text = open(sys.argv[1], encoding="utf-8").read()
    text = re.sub(r"\b[A-Za-z][A-Za-z']*[A-Za-z]\b", lambda m: fix(m.group(0)), text)
    open(sys.argv[1], "w", encoding="utf-8").write(text)
