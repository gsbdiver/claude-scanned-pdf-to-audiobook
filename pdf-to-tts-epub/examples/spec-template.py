"""spec-template.py -- copy this to work/<id>.spec.py and fill it in for one document.

This is the ONLY file you must write per document. It tells ppasm.py what the document is,
which OCR'd pages belong to which chapter, which pages to drop, and any per-document text
surgery. See references/customization-guide.md for the full explanation.
"""
import re  # only needed if you write compiled regexes in EXTRA

# --- identity (printed on the title page) -----------------------------------
TITLE    = "The Document Title"
SUBTITLE = "Optional subtitle (may be empty)"
CONTEXT  = "One factual orienting sentence, read aloud under the title."

# --- page filtering ---------------------------------------------------------
# A page whose dictionary-validity ratio is below this is treated as a map/figure/blank
# and dropped (you summarize it in one sentence instead). 0.74 is a good default; lower it
# for a rough scan whose real pages score low, raise it for a very clean scan.
GARBLE_THRESH = 0.74

# Explicit pages to skip regardless of score: covers, blank dividers, pure footnote/biblio pages.
DROP_PAGES = set()          # e.g. {1, 2, 3, 87}

# Pages to force-KEEP even if they score below GARBLE_THRESH (a sparse but genuinely real page).
KEEP_PAGES = set()

# --- structure: order, headings, and page ranges ---------------------------
# 1-based, inclusive. Read the OCR'd contents page and section starts to get these right.
# A chapter may span multiple ranges. Use the document's own section titles (normalize OCR
# slips like "Iv." -> "IV.").
CHAPTERS = [
    ("Summary",       [(2, 4)]),
    ("Introduction",  [(5, 12)]),
    # ("The Build-Up", [(13, 40), (43, 44)]),
]

# --- per-document regex surgery (optional) ----------------------------------
# (pattern, replacement) applied during assembly. Use for STRUCTURE, not spelling:
#   * re-split a heading that merged into the previous paragraph
#   * fold a quoted "I.../II..." list item back into prose
#   * delete a table block (tight end anchor!) and insert its one-sentence summary
# (source punctuation, including em-dashes, is preserved as-is; do not add rules that rewrite it)
EXTRA = [
    # (re.compile(r"as small as possible\. II\. Program"), "as small as possible.\n\nII. Program"),
    # (re.compile(r"(?s)Table 3.*?Source:.*?\n"), "A table compares ... (one-sentence summary).\n"),
]
