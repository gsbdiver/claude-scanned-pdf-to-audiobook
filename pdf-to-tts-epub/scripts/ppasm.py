#!/usr/bin/env python3
"""ppasm.py SPEC.py WORKSPACE OUT.md -- assemble TTS markdown from OCR pages.

General-purpose assembler for any scanned document. The per-doc SPEC is tiny:
  TITLE, SUBTITLE, CONTEXT  (strings)
  CHAPTERS = [(chapter_title, [(start_page, end_page), ...]), ...]   # 1-based, inclusive
  DROP_PAGES = {ints}        # whole pages to skip (pure footnote/biblio/figure pages)
  EXTRA = [(compiled_regex, replacement), ...]   # map summaries, header fixes
Cleaning is generic: strip classification/NND/page-number/footnote lines, de-hyphenate
line breaks, reflow blank-line-separated paragraphs, drop footnote-reference numbers."""
import re, sys, importlib.util, unicodedata
from lexicon import known
from fixlayer import despace_line

def load(path):
    spec = importlib.util.spec_from_file_location("spec", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def page_ratio(text):
    """fraction of alphabetic tokens that are real words; low => facsimile/garbage page."""
    toks = re.findall(r"[A-Za-z]{2,}", text)
    if not toks: return (0.0, 0)
    return (sum(1 for t in toks if known(t)) / len(toks), len(toks))

BOILER = re.compile(
    r"Declassified per Executive Order|NND Project Number|By:\s*NWD|"
    r"[Tt][Oo][Pp]\s*S[HE]CRET|S[EH]CRET\s*[-\u2013]\s*Sensitive|^\s*SECRET\s*$|^\s*CONFIDENTIAL\s*$|^\s*Sensitive\s*$|"
    r"^\s*FOOTNOTES\s*$|WHEN SEPARATED FROM|UNCLASSIFIED")
PAGENUM = re.compile(r"^\s*[-–]?\s*\d{1,4}\s*[-–]?\s*$")           # lone page number
ROMANJUNK = re.compile(r"^\s*[ivxlcIVXLC]{1,6}\s*$")              # lone roman numeral line
FNOTE_ENTRY = re.compile(r"^\s*\d{1,3}/\s")                        # footnote entry "23/ ..."
SHORTJUNK = re.compile(r"^\s*[^A-Za-z0-9]{0,4}\s*$")              # punctuation/blank speckle

VOWEL = re.compile(r"[aeiouy\u00e6\u00f8\u0153AEIOUY\u00c6\u00d8\u0152]")   # 3.1: also ae/o-slash/oe letters
LIGATURES = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi",
                           "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"})
# Common short words, so a join of real words can be told from random letters.
SHORT_OK = set("a i an as at be by do go he if in is it me my no of on or so to up us we".split())

def _plain(core):
    """core with accents stripped (été -> ete), for the vowel tests only."""
    return "".join(c for c in unicodedata.normalize("NFD", core) if not unicodedata.combining(c))

def _word_ok(w):
    return w.lower() in SHORT_OK or (len(w) >= 3 and known(w))

def _is_join(core):
    """theAir, warEffort, inTHE: a dropped space glued real words together. Every part must be
    a real word. Kept so the spell-gate lists it for a fix, instead of deleting both words."""
    parts = [p for p in re.split(r"(?<=[a-z])(?=[A-Z])", core) if p]
    return len(parts) >= 2 and all(_word_ok(p) for p in parts)

def _segments(core):
    """True if a lowercase token is entirely real words run together (wouldnotbecome, theauthority)."""
    s = core.lower(); n = len(s)
    ok = [True] + [False] * n
    for i in range(1, n + 1):
        for j in range(max(0, i - 24), i):
            if ok[j] and _word_ok(s[j:i]):
                ok[i] = True; break
    return ok[n]

def cap_suspect(core):
    """A capitalized or ALL-CAPS token with an OCR-noise shape (TlIE, CONFIDENTlAL, Aeeae). 3.1 keeps
    these, because an unusual real name can look odd too; spell.py lists them in their own group."""
    core = re.sub(r"['\u2019]s?$", "", core)
    parts = [p for p in re.split(r"[-'\u2019]", core) if len(p) >= 2]
    if len(parts) > 1: return any(cap_suspect(p) for p in parts)
    if re.fullmatch(r"(?:Mc|Mac|De|Da|Di|Du|La|Le|Lo|Van|Von)[A-Z]{2,}", core): return False  # McGARR, LeMAY
    if re.search(r"(?i)[aeiou]{4,}", _plain(core)): return True             # vowel-soup: Aeeae
    if re.search(r"[A-Z][a-z][A-Z]{2,}|[A-Z]{2,}[a-z]+[A-Z]", core): return True  # TlIE, CONFIDENTlAL
    if not core.isupper() and len(core) >= 5 and not VOWEL.search(_plain(core)): return True  # Thrnn
    if (re.search(r"[a-z][A-Z]", core)
            and not re.fullmatch(r"(?:[A-Z][a-z]+)+|(?:Mc|Mac)[A-Z]+", core)):
        return True                                                         # caps chaos: SoUTh
    return False

def _is_garbage(t):
    """Is an UNKNOWN token garbage-shaped (photostat/OCR noise)? Deleted tokens are invisible to
    every later gate, so 3.1 deletes only lowercase noise and keeps everything else:
      * any token containing a digit is kept whole (a deleted digit group turns 184,3O0 into
        184); proofread.py lists suspicious figures for checking against the page image;
      * a token that starts with a capital (name, acronym, abbreviation) is kept for the
        spell-gate's Capitalized / ALL-CAPS lists;
      * joins of real words (theAir, wouldnotbecome) and long real words are kept for the
        spell-gate (3.0's 14-letter rule deleted words like "decentralisation")."""
    core = t.strip("'-")
    if len(core) < 2: return False
    if any(c.isnumeric() for c in core): return False             # 3.1: figures, dates, designators
    if core[0].isupper(): return False                            # 3.1: names/acronyms/XXXXX -> spell-gate
    if re.search(r"(.)\1{3,}", core): return True                 # 4+ repeated char
    plain = _plain(core)
    if len(core) >= 3 and not VOWEL.search(plain): return True    # no vowel at all
    if re.search(r"[a-z][A-Z]", core): return not _is_join(core)  # internal caps: cOlmnand, lLIet
    if _segments(core): return False                              # 3.1: run-together real words
    if re.search(r"(?i)[aeiou]{4,}", plain): return True          # vowel-soup: aeeae, eeeuanly
    return False

def junk_scrub(line):
    """Delete garbage-shaped UNKNOWN tokens; never touch real words or known names."""
    parts = re.split(r"(\W+)", line)
    for k in range(0, len(parts), 2):
        tok = parts[k]
        if not tok or known(tok) or not _is_garbage(tok):
            continue
        # 3.1: a group joined to digits by , . or - is part of a number (184,lll), never junk
        if k >= 2 and parts[k - 1] in (",", ".", "-") and parts[k - 2][-1:].isdigit():
            continue
        if k + 2 < len(parts) and parts[k + 1] in (",", ".", "-") and parts[k + 2][:1].isdigit():
            continue
        parts[k] = ""
    return "".join(parts)

def line_is_garble(line):
    """A line whose tokens are OVERWHELMINGLY non-words is OCR garbage (facsimile
    caption, photostat noise) -- drop it. This runs during assembly, BEFORE the
    OCR-fix passes (fuzzfix/fix_common), so the threshold is deliberately
    conservative: real prose carrying a few scan typos must SURVIVE to be repaired,
    and only true gibberish (almost no valid words) is dropped here. Token-level junk
    scrubbing and the page-level GARBLE_THRESH remove the rest, and whatever slips
    through is caught at the stage-7 spell-gate. Require >=5 tokens so short real
    fragments and headings are never dropped."""
    toks = re.findall(r"[A-Za-z]{2,}", line)
    # 3.1: an unknown capitalized token (LeMay, Saeed, McGARR) is left out of the count;
    # otherwise a sentence listing names would be dropped whole. Known words still count.
    toks = [t for t in toks if not t[0].isupper() or known(t)]
    if len(toks) < 5: return False
    r = sum(1 for t in toks if known(t)) / len(toks)
    return r < 0.40

def clean_pages(text):
    out = []
    for raw in text.split("\n"):
        line = raw.replace("\f", "").rstrip().translate(LIGATURES)   # 3.1: \ufb01rst -> first
        if not line.strip(): out.append(""); continue
        if BOILER.search(line): continue
        if PAGENUM.match(line): continue
        if ROMANJUNK.match(line): continue
        if FNOTE_ENTRY.match(line): continue
        if SHORTJUNK.match(line): continue
        line = junk_scrub(line)
        line = despace_line(line)          # rejoin spurious mid-word spaces (text-layer + OCR)
        if line_is_garble(line): continue
        out.append(line)
    return "\n".join(out)

CLEANWORD = re.compile(r"^[(\[\"'\u201c\u2018]*([A-Za-z]{3,})[.,;:!?)\]\"'\u201d\u2019]*$")

def _margin_junk(line):
    """A line at the top or bottom edge of a page that carries no real word: a handwritten folio
    number ("137 en", "[46 nie"), a stamp fragment, a smudge read as letters. Years and other
    4-digit figures are content and keep the line."""
    toks = line.split()
    if not toks or len(line) > 30: return False
    if any(re.search(r"\d{4}", t) for t in toks): return False
    for t in toks:
        m = CLEANWORD.match(t)
        if m and known(m.group(1)): return False
    return True

def trim_margins(page):
    """Drop margin-junk lines from the top and bottom of one page (never from between text lines)."""
    lines = page.split("\n")
    def strip_edge(ls):
        while ls and (not ls[0].strip() or _margin_junk(ls[0])): ls = ls[1:]
        return ls
    lines = strip_edge(lines)
    lines = list(reversed(strip_edge(list(reversed(lines)))))
    return "\n".join(lines)

def join_pages(pages):
    """Join page texts. A page that ends mid-sentence (no closing punctuation, a hyphen, or the next
    page starts in lower case) runs on into the next page instead of starting a new paragraph."""
    out = ""
    for t in pages:
        t = t.strip("\n")
        if not t.strip(): continue
        if not out: out = t; continue
        last = out.rstrip().split("\n")[-1].rstrip()
        first = t.lstrip().split("\n")[0].lstrip()
        core = re.sub(r"\s+\d{1,3}/$", "", last)          # a trailing footnote marker does not end a sentence
        listy = re.match(r"([a-z]{1,2}[.)]|\([a-z0-9]{1,3}\))\s", first)   # "b. Damage..." starts an item
        runs_on = core.endswith("-") or (re.match(r"[a-z]", first) and not listy) or \
            not re.search(r"[.?!:;][\"'\u201d\u2019)\]]*$", core)
        out = out.rstrip() + ("\n" if runs_on else "\n\n") + t.lstrip()
    return out

def dehyphenate(text):
    """Join a word broken across a line ("nego-/tiating"), but keep a real compound's hyphen
    ("accommodation-/prone", "dry-/season") when both halves are words and the join is not.
    Stray scan marks at the start of the next line ("accom-/'plished") are skipped."""
    def j(m):
        a, b = m.group(1), m.group(2)
        if known(a + b) or not (known(a) and known(b)):
            return a + b
        return a + "-" + b
    return re.sub(r"([A-Za-z]+)-\n[ \t\u2018\u2019'.,\u00b7\u2022]*([a-z][A-Za-z]*)", j, text)

def reflow(text):
    # blank-line-separated paragraphs; join intra-paragraph line breaks with a space
    paras = re.split(r"\n\s*\n", text)
    res = []
    for p in paras:
        p = " ".join(seg.strip() for seg in p.split("\n") if seg.strip())
        p = re.sub(r"\s+", " ", p).strip()
        if len(p) >= 2: res.append(p)
    return "\n\n".join(res)

FNREF = [
    (re.compile(r'(?<=\S) +\d{1,3}[a-z]?/(?=\s|$)'), ""),   # 3.2: "ports, 17/ and", "study 33/ showed", "11a/"
    (re.compile(r'(?<=[.\"\)\']) +\d{1,3}/(?=\s|$)'), ""),   # "...end." 23/
    (re.compile(r'(?<=[a-z]) ?\b\d{1,3}/(?= [A-Z])'), ""),    # mid "...word 14/ Next"
    (re.compile(r"\s+[a-z]/\s+"), " "),                       # " a/ " footnote letter
]

def main():
    spec = load(sys.argv[1]); ws = sys.argv[2]; out = sys.argv[3]
    drop = getattr(spec, "DROP_PAGES", set())
    keep = getattr(spec, "KEEP_PAGES", set())
    thresh = getattr(spec, "GARBLE_THRESH", 0.74)   # facsimile/garbage pages score below this
    chapters_md = []
    dropped = []
    for title, ranges in spec.CHAPTERS:
        buf = []
        for (s, e) in ranges:
            for pg in range(s, e + 1):
                if pg in drop: continue
                try:
                    t = open(f"{ws}/pages_txt/p-{pg:03d}.txt", encoding="utf-8", errors="replace").read()
                except FileNotFoundError:
                    continue
                if pg not in keep:
                    r, n = page_ratio(t)
                    if n < 15 or r < thresh:      # blank/map/facsimile -> not transcribable
                        dropped.append((pg, round(r, 2), n)); continue
                buf.append(trim_margins(clean_pages(t)))
        body = join_pages(buf)
        body = dehyphenate(body)
        body = reflow(body)
        for rx, rp in FNREF: body = rx.sub(rp, body)
        for rx, rp in getattr(spec, "EXTRA", []): body = rx.sub(rp, body)
        body = re.sub(r"[ \t]{2,}", " ", body)
        body = re.sub(r"\n{3,}", "\n\n", body).strip()
        chapters_md.append(f"## {title}\n\n{body}")
    doc = f"# {spec.TITLE}\n\n*{spec.CONTEXT}*\n\n" + "\n\n".join(chapters_md) + "\n"
    open(out, "w", encoding="utf-8").write(doc)
    print(f"wrote {out}: {len(doc):,} chars, {len(spec.CHAPTERS)} chapters")
    print(f"auto-dropped {len(dropped)} non-transcribable pages (blank/map/facsimile)")

if __name__ == "__main__":
    main()
