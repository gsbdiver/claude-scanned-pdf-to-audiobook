#!/usr/bin/env python3
"""spell.py MD -- the SPELL-GATE. Flag every token in MD that is not a valid word.

Uses the shared, portable dictionary from lexicon.py -- the SAME word set that
fuzzfix and the assembler use, including the project whitelist -- so the gate is
consistent with the rest of the pipeline and works on Linux or macOS (no hardcoded
dictionary paths). Output is grouped (ALL-CAPS / Capitalized / lowercase) so a human
can tell acronyms and proper nouns from genuine OCR errors; the lowercase group is
where real errors almost always live.

Quality ladder -- share of non-word OCCURRENCES over all alphabetic word tokens:
    A   0.00%      A-  <= 0.85%     B+  <= 1.5%
    B   <= 2.5%    B-  <= 4.0%      C+  > 4.0%
Drive the lowercase group to zero (grade A). When a flagged token is a correctly
spelled name / place / acronym, add it to whitelist.py rather than mangling it.
"""
import re, sys, collections
from pathlib import Path
from lexicon import known, VALID
from ppasm import cap_suspect
from fuzzfix import suggest

text = Path(sys.argv[1]).read_text(encoding="utf-8")
text = re.sub(r"\*\*?([^*]+)\*\*?", r"\1", text)        # drop md emphasis
text = re.sub(r"(?m)^#{1,6}\s+", "", text)              # drop md heading marks
toks = re.findall(r"[A-Za-z][A-Za-z'\-]*[A-Za-z]|[A-Za-z]", text)

freq = collections.Counter(toks)
bad = collections.Counter({t: n for t, n in freq.items() if not known(t)})

allcaps = {t: n for t, n in bad.items() if t.isupper() and len(t) >= 2}
cap_all = {t: n for t, n in bad.items() if t[0].isupper() and not t.isupper()}
cap_noise = {t: n for t, n in cap_all.items() if cap_suspect(t)}       # 3.1: likely OCR noise
cap     = {t: n for t, n in cap_all.items() if t not in cap_noise}
low     = {t: n for t, n in bad.items() if t[0].islower()}

def dump(label, d):
    items = sorted(d.items(), key=lambda kv: (-kv[1], kv[0]))
    print(f"\n===== {label}: {len(d)} distinct, {sum(d.values())} occurrences =====")
    print(" ".join(f"{t}({n})" if n > 1 else t for t, n in items))

tot, nonword = sum(freq.values()), sum(bad.values())
pct = (100.0 * nonword / tot) if tot else 0.0
grade = ("A" if pct == 0 else "A-" if pct <= 0.85 else "B+" if pct <= 1.5 else
         "B" if pct <= 2.5 else "B-" if pct <= 4.0 else "C+")

print(f"dictionary surface forms: {len(VALID):,}", file=sys.stderr)
print(f"\nTOTAL word tokens in doc: {tot:,}; distinct: {len(freq):,}")
print(f"NOT in dictionary: {len(bad)} distinct, {nonword} occurrences ({pct:.2f}%)  grade~{grade}")
dump("ALL-CAPS (acronyms etc.)", allcaps)
# 3.1: fuzzfix no longer repairs capitalized tokens, so show its one-swap suggestion for a quick
# per-document fix ("Secrelary->Secretary?"). Never apply it to a name.
cap = {(f"{t}->{suggest(t)}?" if suggest(t) else t): n for t, n in cap.items()}
dump("Capitalized (names / proper nouns / sentence-start)", cap)
dump("Capitalized, OCR-noise shapes (fix, or confirm before whitelisting)", cap_noise)
dump("lowercase (most likely genuine errors)", low)
