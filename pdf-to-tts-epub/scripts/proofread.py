#!/usr/bin/env python3
"""
proofread.py -- Scan cleaned Markdown for residual issues.

Reports problems by category. Does NOT auto-fix. When this finds something,
add the fix to spec.py EXTRA, fix_common.py, or the per-document fix module
and re-run build_doc.sh. Never hand-edit the Markdown output.

This is a PRE-SHIP GATE. Exit code is nonzero when issues are found so it can
be wired into a build script (e.g. `python3 proofread.py book.md || exit 1`)
to make it impossible to ship a dirty book silently.

Usage:
    python3 proofread.py <markdown_file>
    python3 proofread.py <markdown_file> --strict   # title-page "---" also fails

Exits 0 if clean, 1 if issues found. Issues printed to stdout in categories.

WHY THIS FILE WAS HARDENED (see SKILL.md "Known failure modes"):
The original gate caught orphan lines and line-based table remnants, but a
multi-volume run surfaced defects that slipped through and shipped:
  * Tables reflowed onto ONE long line read as prose to a line-based scan
    -> added a paragraph-level dense-number detector.
  * Footnote markers like " a/ <Any ..." (no uppercase right after) evaded the
    old footnote check -> broadened the footnote detectors.
  * Cent-sign / brace / pipe OCR artifacts were not checked at all.
  * Malformed Roman/Corps numerals (ITI, IIL, TI Corps) were not checked.
  * (An em-dash check existed in 2.x; it was retired in 3.0 because source
    punctuation, including em-dashes, is preserved.)
  * An empty section left "(Section text not located.)" with no detector.
Each of those is now a check below. 3.1 added three advisories once numbers stopped being
deleted: digit-heavy sentences, figures to verify, and bare footnote markers.
"""

import re
import sys
from pathlib import Path


def _line_of(text, idx):
    return text[:idx].count("\n") + 1


def _ctx(text, start, end, pad=40):
    return text[max(0, start - pad):end + pad].replace("\n", " ")


def check_classifications(text):
    issues = []
    patterns = [
        (r"\bTOP\s+S[REH]?CRET\b", "Classification leak"),
        (r"\bS[REH]?CRET\s*-\s*Sensitive\b", "Classification leak"),
        (r"\bSensitive\b", "Classification marker ('Sensitive')"),
        (r"\bCONFIDENTIAL\b(?!\s+(?:source|informant|memo|memorandum|communication))", "Classification leak"),
        (r"\bFOUO\b", "Classification leak"),
        (r"\bNOFORN\b", "Classification leak"),
    ]
    for i, line in enumerate(text.split("\n"), 1):
        for pat, hint in patterns:
            if re.search(pat, line):
                issues.append((i, line.strip()[:120], hint))
    return issues


def check_declassification_stamps(text):
    issues = []
    patterns = [
        r"Declassified per Executive Order",
        r"NND Project Number",
        r"By:\s*NWD\s+Date",
        r"\bxecutive Order 13526",
        r"\bNND\s*633\d{2}",
    ]
    for i, line in enumerate(text.split("\n"), 1):
        for pat in patterns:
            if re.search(pat, line, re.I):
                issues.append((i, line.strip()[:120], "Declassification stamp"))
    return issues


def check_footnote_refs(text):
    """In-body footnote references that survived stripping. Broadened: trailing
    context relaxed so markers before punctuation, '<', or quotes also catch."""
    issues = []
    for m in re.finditer(r"(?<=[.\"\)])\s+\d{1,3}/(?=\s)", text):
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end()),
                       "Footnote ref number after sentence"))
    for i, line in enumerate(text.split("\n"), 1):
        if re.match(r"^\s*\d{1,3}/\s*$", line):
            issues.append((i, line.strip(), "Lone footnote ref"))
    for m in re.finditer(r"(?<=[\w\)\.,])\s[a-z]/\s(?=\S)", text):
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end()),
                       "Lettered footnote ref"))
    for m in re.finditer(r"[a-z][.,]?\s\d{1,3}/\s[A-Za-z]", text):
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end()),
                       "Footnote ref mid-prose"))
    return issues


def _known_word(w):
    try:
        from lexicon import known
        return known(w)
    except Exception:
        return False


def check_ocr_garbage(text):
    issues = []
    for m in re.finditer(r"(?<![\w.])@(?![\w])", text):
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 30),
                       "@ symbol; likely OCR for 'a' or 'of'"))
    for m in re.finditer(r"[{}|\u00a2\u00a9\u00a7]", text):
        ch = m.group(0)
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 30),
                       f"Stray '{ch}' (likely OCR artifact)"))
    for m in re.finditer(r"\[[a-z0-9]{3,8}\]", text):
        if m.group(0).lower() == "[sic]":
            issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 30),
                           "Bracketed '[sic]' (decide: keep or fold)"))
        elif not _known_word(m.group(0)[1:-1]):     # 3.2: "[him]", "[the]" are editorial insertions
            issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 30),
                           "Bracketed OCR garbage"))
    for m in re.finditer(r"(?<![.!?])\.\.(?![.!?])", text):
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end()),
                       "Doubled period (likely OCR)"))
    for m in re.finditer(r"\b[a-z]{2,}[A-Z][a-z]{2,}\b", text):
        if re.match(r"(Mc|Mac)", m.group(0)):
            continue
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 25),
                       "camelCase join (likely a dropped space/period)"))
    return issues


def check_numerals(text):
    """Malformed Roman / Corps numerals (ITI Corps, IIL Corps, TI Corps, Vv.).

    Only flags a "<token> Corps" when <token> looks like a *botched numeral*
    (built from the OCR-confusable set I/V/X/T/L/J/1), so real phrases like
    "by Corps" or "ARVN Corps" are not flagged."""
    issues = []
    valid_corps = {"I Corps", "II Corps", "III Corps", "IV Corps"}
    for m in re.finditer(r"\b([A-Za-z0-9]{1,4}) Corps\b", text):
        token = m.group(0)
        head = m.group(1)
        if token in valid_corps or re.fullmatch(r"(I|II|III|IV)", head):
            continue
        if re.fullmatch(r"[IVXTLJ1]{2,4}", head):
            issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 25),
                           f"Malformed Corps numeral '{token}'"))
    for m in re.finditer(r"(?<![A-Za-z])(Iv|Vv|TI|TII|ITI|IIL|ITT)\.", text):
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 25),
                       f"Malformed Roman numeral '{m.group(1)}.'"))
    return issues


def check_dangling_fragments(text):
    issues = []
    for i, line in enumerate(text.split("\n"), 1):
        stripped = line.strip()
        m = re.match(r"^([a-z]{1,3})[\.,)]\s+[A-Z]", stripped)
        if m:
            issues.append((i, stripped[:80], f"Para starts with fragment '{m.group(1)}.' "))
        m = re.match(r"^(nd|ce|ng|ed|er|ly)\s+(of|to|the|a|an|in|on|by)\b", stripped, re.I)
        if m:
            issues.append((i, stripped[:80], f"Para starts with word fragment '{m.group(1)}'"))
    return issues


def check_orphan_lines(text, strict=False):
    issues = []
    paragraphs = re.split(r"\n\s*\n", text)
    line_pos = 1
    for p in paragraphs:
        p_stripped = p.strip()
        line_count = p.count("\n") + 1
        is_title_rule = p_stripped == "---"
        if 0 < len(p_stripped) < 8 and not p_stripped.startswith("#"):
            if is_title_rule and not strict:
                pass
            else:
                issues.append((line_pos, repr(p_stripped), "Orphan tiny paragraph"))
        if len(p_stripped) > 0 and len(p_stripped) < 40 and not is_title_rule:
            alpha = sum(c.isalnum() for c in p_stripped)
            if alpha < len(p_stripped) / 3:
                issues.append((line_pos, repr(p_stripped), "Mostly-punctuation paragraph"))
        line_pos += line_count + 1
    return issues


def check_outline_shells(text):
    issues = []
    for i, line in enumerate(text.split("\n"), 1):
        if re.match(r"^\s*(?:\([0-9]+\)\s*){3,}\s*$", line):
            issues.append((i, line.strip(), "Empty outline shell"))
    return issues


def _digit_heavy_lines(text):
    for i, line in enumerate(text.split("\n"), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        tokens = stripped.split()
        if len(tokens) < 4:
            continue
        digit_tokens = sum(1 for t in tokens if any(c.isdigit() for c in t))
        if digit_tokens / len(tokens) > 0.6:
            run = longest = 0
            for t in tokens:                    # longest run of bare numbers ("3,600 4,200 4,800")
                run = run + 1 if re.fullmatch(r"[\d,.:;%$()]+", t) else 0
                longest = max(longest, run)
            sentence = bool(re.search(r"[.!?][\"')\]\u201d\u2019]?$", stripped)
                            and re.search(r"\b[a-z]{3,}\b", stripped) and longest < 4)
            yield i, stripped, sentence


def check_table_remnants_lines(text):
    return [(i, s[:100], "Likely table remnant (digit-heavy line)")
            for i, s, sentence in _digit_heavy_lines(text) if not sentence]


def check_digit_heavy_sentences(text):
    """3.1: a digit-heavy line that reads as a sentence ("June 18, 1965: 27 B-52s, 30 tons.")
    is usually real prose, so it is advisory rather than a HARD fail."""
    return [(i, s[:100], "Digit-heavy sentence; confirm prose, not a table row")
            for i, s, sentence in _digit_heavy_lines(text) if sentence]


_SUSPECT_FIGURES = [
    (re.compile(r"\d[OoIlSsBbGgqZz]\d"), "letter inside a number (O/0, l/1, S/5, B/8, G/6, Z/2)"),
    (re.compile(r"(?<![A-Za-z0-9])[lIO]\d{1,3}(?:st|nd|rd|th|s)?(?![A-Za-z0-9])"),
     "letter in place of a digit (l965 for 1965, l7th for 17th?)"),
    (re.compile(r"(?<![A-Za-z0-9])\d{3}[SOlIBGZ](?![A-Za-z0-9])"), "letter in place of a last digit (196S?)"),
    (re.compile(r"\d,(?=[0-9OoIlSBGZ]*[A-Za-z])[0-9OoIlSBGZ]{3}(?![A-Za-z0-9])"),
     "letter in a thousands group (1,ooo for 1,000?)"),
    (re.compile(r"\d;\d"), "semicolon inside a number"),
    (re.compile(r"(?<![\d,])\d{1,3},(?:\d{1,2}|\d{4,})(?![\d,])"), "comma group that is not three digits"),
    (re.compile(r"(?<![\d,.])(?:19|20)\d{3}(?![\d,]|\.\d)"), "five-digit year-like number (1930s read as 19305?)"),
    (re.compile(r"(?<![A-Za-z0-9])(?=[0-9OoIl]*\d)(?=[0-9OoIl]*[OoIl])[0-9OoIl]{2,4}(?![A-Za-z0-9])"),
     "digit and letter mix (I1, 1l, O0)"),
]


def check_suspect_figures(text):
    """3.1: since 3.1 every digit-bearing token is kept as scanned, so a misread figure is read
    aloud as fact unless someone checks it. List the shapes OCR typically produces; verify each
    against the page image and flag an unclear one "(original figure unclear)"."""
    issues = []
    for tok in re.finditer(r"\S+", text):
        if not any(c.isdigit() for c in tok.group(0)):
            continue
        for rx, hint in _SUSPECT_FIGURES:   # one line per suspicious token, first rule wins
            if rx.search(tok.group(0)):
                issues.append((_line_of(text, tok.start()), _ctx(text, tok.start(), tok.end(), 30), hint))
                break
    return issues


def check_bare_footnote_markers(text):
    """3.1: a 1-3 digit number glued to or just after sentence punctuation is often a footnote
    marker without the "/" (3.0 hid these only because it deleted every number). Flag, never
    delete: a page reference ("p.23") or a count ("campaign. 147 Americans") can look the same."""
    pats = [
        (re.compile(r"(?<=[a-z][.!?;:,\"\u201d\u2019)])\d{1,3}(?=\s|$)", re.M), "number glued to punctuation"),
        (re.compile(r"(?<=[A-Za-z0-9][.!?\"\u201d\u2019)]) \d{1,3}(?=\s*$)", re.M), "number ending a paragraph"),
        (re.compile(r"(?<=[a-z][.!?\"\u201d\u2019)]) \d{1,3}(?= [A-Z][a-z])"), "number between sentences"),
    ]
    issues = []
    for rx, hint in pats:
        for m in rx.finditer(text):
            issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 30),
                           f"{hint} (footnote marker? strip it with a per-document EXTRA rule)"))
    return sorted(issues)


def check_table_remnants_paragraphs(text):
    """A reflowed table reads as one long prose line to a line scan. Flag any
    paragraph carrying a dense cluster of bare 2-6 digit numbers."""
    issues = []
    paragraphs = re.split(r"\n\s*\n", text)
    line_pos = 1
    for p in paragraphs:
        p_stripped = p.strip()
        line_count = p.count("\n") + 1
        if not p_stripped.startswith("#") and len(p_stripped) < 600:
            bare = re.findall(r"(?<![A-Za-z])\d{2,6}(?![A-Za-z])", p_stripped)
            words = re.findall(r"[A-Za-z]{3,}", p_stripped)
            ratio = len(bare) / max(1, len(words))
            if len(bare) >= 8 and ratio > 0.4:
                issues.append((line_pos, p_stripped[:110],
                               f"Probable surviving table ({len(bare)} bare numbers; review/summarize)"))
            elif len(bare) >= 8:
                issues.append((line_pos, p_stripped[:110],
                               f"Dense numbers ({len(bare)}); confirm prose vs table"))
        line_pos += line_count + 1
    return issues


def check_missing_sections(text):
    """A section whose body never resolved, or a chapter with almost no body."""
    issues = []
    for m in re.finditer(r"\(Section text not located\.?\)", text):
        issues.append((_line_of(text, m.start()), _ctx(text, m.start(), m.end(), 20),
                       "EMPTY SECTION -- content misfiled (see header-merge failure mode)"))
    chunks = re.split(r"(?m)^(##\s+.*)$", text)
    for k in range(1, len(chunks) - 1, 2):
        heading = chunks[k].strip()
        body = chunks[k + 1] if k + 1 < len(chunks) else ""
        prose = re.sub(r"(?m)^#{3,}\s+.*$", "", body)
        if len(prose.strip()) < 200:
            ln = text[:text.find(chunks[k])].count("\n") + 1 if chunks[k] in text else 0
            issues.append((ln, heading[:80],
                           f"Chapter body very short ({len(prose.strip())} chars) -- verify nothing was misfiled"))
    return issues


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) != 1:
        sys.exit("Usage: proofread.py <markdown_file> [--strict]")
    strict = "--strict" in flags
    md_path = Path(args[0])
    text = md_path.read_text(encoding="utf-8")

    # HARD failures: unambiguous defects that must never ship. Nonzero exit.
    hard_checks = [
        ("Classification leaks", check_classifications),
        ("Declassification stamps", check_declassification_stamps),
        ("Footnote references in body", check_footnote_refs),
        ("OCR garbage characters", check_ocr_garbage),
        ("Malformed numerals", check_numerals),
        ("Empty outline shells", check_outline_shells),
        ("Table remnants (line)", check_table_remnants_lines),
        ("Missing or misfiled sections", check_missing_sections),
    ]
    # ADVISORY: needs a human eyeball but is often legitimate (figure-lists read
    # aloud fine; a genuine page-break fragment needs fixing). Does NOT block.
    advisory_checks = [
        ("Dangling page-boundary fragments", check_dangling_fragments),
        ("Orphan lines", lambda t: check_orphan_lines(t, strict=strict)),
        ("Dense-number paragraphs (confirm prose vs surviving table)",
         check_table_remnants_paragraphs),
        ("Digit-heavy sentences (confirm prose vs table row)", check_digit_heavy_sentences),
        ("Figures to verify against the page image", check_suspect_figures),
        ("Bare footnote markers", check_bare_footnote_markers),
    ]

    def run(checks):
        n = 0
        for label, fn in checks:
            issues = fn(text)
            if not issues:
                continue
            print(f"\n=== {label} ({len(issues)}) ===")
            seen = set()
            for line_num, snippet, hint in issues:
                key = (snippet, hint)
                if key in seen:
                    continue
                seen.add(key)
                print(f"  L{line_num}: [{hint}]")
                print(f"    {snippet}")
                n += 1
        return n

    print("########## HARD CHECKS (block ship) ##########")
    hard = run(hard_checks)
    print("\n########## ADVISORY (review, does not block) ##########")
    adv = run(advisory_checks)

    print("\n" + "=" * 60)
    if hard == 0:
        print(f"HARD CHECKS PASS. ({adv} advisory item(s) to eyeball.)")
        if adv:
            print("Advisory items are usually fine (figures read aloud as prose), "
                  "but confirm none is a real surviving table or fragment.")
        sys.exit(0)
    else:
        print(f"{hard} HARD issue(s) -- DO NOT SHIP. Add fixes to spec.py EXTRA / fix_common.py / "
              f"the per-doc fix module and re-run build_doc.sh. "
              f"({adv} advisory item(s) also listed.) Never hand-edit the Markdown.")
        sys.exit(1)


if __name__ == "__main__":
    main()
