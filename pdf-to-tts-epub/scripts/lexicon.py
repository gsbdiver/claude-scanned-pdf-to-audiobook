"""lexicon.py -- build the set of valid English surface forms once, expose known().

Portable hunspell lookup: searches common dictionary locations (and $PPTTS_DICT_DIR)
so this works on Linux and macOS. Expands the .aff affix rules over the .dic stems to
get ~165k surface forms. If only a .dic is found (no .aff), falls back to bare stems.
Honors an optional sibling whitelist.py (WHITELIST set of extra legitimate tokens)."""
import os, re, glob, collections

_CANDS = []
if os.environ.get("PPTTS_DICT_DIR"):
    _CANDS.append(os.environ["PPTTS_DICT_DIR"])
_CANDS += [
    "/usr/share/hunspell", "/usr/share/myspell", "/usr/share/myspell/dicts",
    "/opt/homebrew/share/hunspell", "/usr/local/share/hunspell",
    os.path.expanduser("~/Library/Spelling"), "/Library/Spelling", "/System/Library/Spelling",
]

def _find(stem):
    for d in _CANDS:
        for name in (f"en_US.{stem}", f"en-US.{stem}", f"en_GB.{stem}"):
            p = os.path.join(d, name)
            if os.path.exists(p):
                return p
    for d in _CANDS:
        hits = glob.glob(os.path.join(d, f"en[_-]*.{stem}"))
        if hits:
            return hits[0]
    return None

_dic = _find("dic")
if not _dic:
    raise SystemExit(
        "lexicon.py: no hunspell English dictionary found. Install one:\n"
        "  Debian/Ubuntu : apt-get install -y hunspell-en-us\n"
        "  macOS (brew)  : brew install hunspell   (or set PPTTS_DICT_DIR to a folder\n"
        "                  that contains en_US.dic / en_US.aff)\n")
_aff = _find("aff")

def _read(p):
    return open(p, encoding="utf-8", errors="replace").read().splitlines() if p else []

# --- parse affix rules (PFX/SFX) -------------------------------------------
pfx = collections.defaultdict(list); sfx = collections.defaultdict(list)
_A = _read(_aff); i = 0
while i < len(_A):
    p = _A[i].split()
    if len(p) >= 4 and p[0] in ("PFX", "SFX"):
        flag, kind = p[1], p[0]
        try: n = int(p[3])
        except ValueError: n = 0
        for j in range(1, n + 1):
            if i + j >= len(_A): break
            q = _A[i + j].split()
            if len(q) < 4: continue
            strip = "" if q[2] == "0" else q[2]
            add = "" if q[3] == "0" else q[3]
            cond = "" if (len(q) < 5 or q[4] == ".") else q[4]
            (pfx if kind == "PFX" else sfx)[flag].append((strip, add, cond))
        i += n + 1
    else:
        i += 1

def _sfx(w, st, ad, co):
    if co and not re.search(co + r"$", w): return None
    if st and not w.endswith(st): return None
    return w[:len(w) - len(st)] + ad
def _pfx(w, st, ad, co):
    if co and not re.search(r"^" + co, w): return None
    if st and not w.startswith(st): return None
    return ad + w[len(st):]

# --- expand all surface forms ----------------------------------------------
VALID = set()
for line in _read(_dic)[1:]:
    line = line.strip()
    if not line: continue
    word, _, flags = line.partition("/"); word = word.strip()
    if not word: continue
    VALID.add(word.lower())
    sf = [f for f in flags if f in sfx]; pf = [f for f in flags if f in pfx]
    forms = {word}
    for f in sf:
        for (st, ad, co) in sfx[f]:
            r = _sfx(word, st, ad, co)
            if r: forms.add(r)
    for f in pf:
        for (st, ad, co) in pfx[f]:
            for b in list(forms):
                r = _pfx(b, st, ad, co)
                if r: forms.add(r)
    for s in forms: VALID.add(s.lower())
VALID.update("a i o ok vs etc".split())

try:
    from whitelist import WHITELIST
    VALID |= {w.lower() for w in WHITELIST}
except Exception:
    pass

def known(tok):
    t = tok.lower().strip("'-")
    if not t: return True
    if t in VALID: return True
    for suf in ("'s", "'", "s'"):
        if t.endswith(suf) and t[:-len(suf)] in VALID: return True
    if "-" in t or "'" in t:
        parts = [p for p in re.split(r"[-']", t) if p]
        if parts and all(p in VALID or p.isdigit() for p in parts): return True
    return False
