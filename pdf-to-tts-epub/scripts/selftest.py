#!/usr/bin/env python3
"""selftest.py -- guard against silent data loss in assembly and polishing (added in 3.1).

Run after any change to ppasm.py, fixlayer.py, fuzzfix.py, epubpolish.py or the proofread
advisories:
    python3 scripts/selftest.py
Each case runs a whole sentence through the real code and checks the output. Exits 0 when
every check passes; exits 1 and lists the failures otherwise. Needs the same hunspell
dictionary as lexicon.py."""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ppasm import clean_pages, cap_suspect  # noqa: E402
from fuzzfix import fix as fuzz  # noqa: E402
from epubpolish import polish_html  # noqa: E402
import proofread  # noqa: E402

FAILS = []


def check(ok, what):
    if not ok:
        FAILS.append(what)


def keeps(sentence, *tokens):
    """Assembly must keep the line and every listed token exactly as written."""
    out = clean_pages(sentence)
    for tok in tokens:
        check(tok in out, f"assembly lost {tok!r}: {sentence!r} -> {out!r}")


def drops(sentence, junk, real):
    """Assembly must remove every junk token and keep every real word."""
    out = clean_pages(sentence)
    for tok in junk:
        check(tok not in out, f"assembly kept junk {tok!r}: {out!r}")
    for tok in real:
        check(tok in out, f"assembly lost {tok!r} while removing junk: {out!r}")


def flagged(fn, text, needle):
    return any(needle in snippet for _, snippet, _ in fn(text))


# 1. Numbers are kept whole, including a group damaged by OCR (3.0 deleted every multi-digit
#    number; deleting only the damaged group would turn 184,3O0 into 184).
keeps("Troop strength reached 184,3O0, up from 23,o00 in 1964.", "184,3O0", "23,o00", "1964")
keeps("Strength rose to 184,lll men, then 1,lOl.", "184,lll", "1,lOl")
keeps("In 1965 the 17th parallel, 184,300 men, the 101st, the 3d Division, B-52s, F-105s, "
      "M16A1, 0600hrs, 220743Z, a 1½ inch pipe and the 1930s.",
      "1965", "17th", "184,300", "101st", "3d", "B-52s", "F-105s", "M16A1", "0600hrs",
      "220743Z", "1½", "1930s")

# 2. Names and acronyms survive, and a line of names is not dropped as garble.
keeps("Present: LeMay, DePuy, McGarr, DaCosta, Westmoreland and Harkins.",
      "LeMay", "DePuy", "McGarr", "DaCosta", "Westmoreland", "Harkins")
keeps("Present: Saeed, Daoud, Aoun, Raouf and Naeem.", "Present", "Saeed", "Daoud", "Naeem")
keeps("Messrs. Georgiou, Ioannou, Nikolaou, Andreou and Kyprianou attended.", "Georgiou", "attended")
keeps("SIGNED: McGARR, McCONE, LeMAY, DePUY and DaCOSTA", "McGARR", "LeMAY", "DaCOSTA")
keeps("The JCS, the GVN, the DRV, the NVN and the NLF met.", "GVN", "DRV", "NVN", "NLF")
keeps("The name (XXXXX) was redacted.", "XXXXX")
keeps("They struck Da Nang and the Viet Cong.", "Da Nang", "Viet Cong")

# 3. Joins of real words, long words, accented words, ligatures and common abbreviations are
#    kept for the spell-gate.
keeps("The plan for theAir Force and a seriousIssue for theauthority, which wouldnotbecome law.",
      "theAir", "seriousIssue", "theauthority", "wouldnotbecome")
keeps("The été report, déjà vu, the ﬁrst manoeuvres.", "été", "déjà", "first", "manoeuvres")
keeps("The acknowledgements on decentralisation and organisational change.",
      "acknowledgements", "decentralisation", "organisational")
keeps("Agent Orange mixed 2,4-dichlorophenoxyacetic acid with brød, træ and https links at 120 kts.",
      "dichlorophenoxyacetic", "brød", "træ", "https", "kts")

# 4. Lowercase OCR junk is still removed, without touching the real words around it.
drops("The report cOlmnand noted that the lLIet program had aeeae eeeuanly stalled xxxxx theQzxv today.",
      junk=["cOlmnand", "lLIet", "aeeae", "eeeuanly", "xxxxx", "theQzxv"],
      real=["report", "noted", "program", "stalled", "today"])

# 5. fuzzfix repairs lowercase confusions but never rewrites a name.
check(fuzz("militery") == "military", "fuzzfix no longer repairs 'militery'")
for name in ("LaRue", "Harkins", "LeMond", "DeVore", "Doan", "Thiet"):
    check(fuzz(name) == name, f"fuzzfix rewrote the name {name!r} -> {fuzz(name)!r}")

# 6. Noise-shaped capitalized tokens are told apart from names (spell.py's noise group).
for tok in ("TlIE", "CONFIDENTlAL", "Aeeae", "Thrnn", "SoUTh"):
    check(cap_suspect(tok), f"cap_suspect missed noise {tok!r}")
for tok in ("LeMay", "DaCosta's", "McGarr", "DePuy", "GVN", "Westmoreland", "Saeed", "Georgiou",
            "Xiao", "Boileau", "McGARR", "LeMAY", "MSgt"):
    check(not cap_suspect(tok), f"cap_suspect called a name noise: {tok!r}")

# 7. The proofread advisories see what assembly now keeps, without flagging clean figures.
check(flagged(proofread.check_suspect_figures, "reached 184,3O0, up from 23,300 in 1964.", "184,3O0"),
      "figures advisory missed 184,3O0")
check(flagged(proofread.check_suspect_figures, "the war began in l965 and ended", "l965"),
      "figures advisory missed l965")
check(flagged(proofread.check_suspect_figures, "well below the standards of the 19305.", "19305"),
      "figures advisory missed '19305.' at sentence end")
check(not proofread.check_suspect_figures(
      "In 1965 the 17th parallel, 184,300 men, M16A1, 220743Z, 4,500, 12.5 percent."),
      "figures advisory flagged clean figures")
check(flagged(proofread.check_bare_footnote_markers, "a far heavier campaign. 147", "147"),
      "footnote advisory missed a paragraph-final marker")
check(flagged(proofread.check_bare_footnote_markers, "since the Gulf incidents.23 General LeMay", "23"),
      "footnote advisory missed a glued marker")
dated = "June 18, 1965: 27 B-52s, 30 tons."
check(not proofread.check_table_remnants_lines(dated), "HARD table check fails a dated sentence")
check(proofread.check_digit_heavy_sentences(dated), "dated sentence not listed as an advisory")
check(proofread.check_table_remnants_lines("April 1500 2100 3600 4800"), "HARD table check missed a table row")
check(proofread.check_table_remnants_lines("Sorties 3,600 4,200 4,800 5,100 6,000 per month."),
      "HARD table check missed a number run that ends like a sentence")

# 8. Polishing an existing EPUB keeps numbers, names and dashes; entities decode to the same
#    characters (&, <, > stay escaped), and no letter beside an entity is rewritten.
src = ("<p>In 1965 the GVN asked LeMay for 184,300 men — dash&#x2014;here&nbsp;and &amp; more "
       "at the caf&#233; near the cath&#233;dral, 1 &lt; 2.</p>")
out = polish_html(src)
for tok in ("1965", "GVN", "LeMay", "184,300", "—", "&amp;", "&lt;", "café", "cathédral"):
    check(tok in out, f"polish lost {tok!r}: {out!r}")
check(html.unescape(out) == html.unescape(src), f"polish changed the text: {out!r}")

if FAILS:
    print("\n".join(FAILS))
    print(f"SELFTEST FAILED ({len(FAILS)} problem(s))")
    sys.exit(1)
print("SELFTEST PASS: numbers, names, acronyms, joins and entities kept; junk removed; advisories fire")
