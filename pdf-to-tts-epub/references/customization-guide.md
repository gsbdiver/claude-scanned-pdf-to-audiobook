# Customizing the pipeline per document

The only file you must write for a new document is `spec.py`. Two optional files (`whitelist.py` additions, a per-document
`fix_<id>.py`) handle names and stubborn errors. Nothing else changes.

## spec.py - the document map

```python
TITLE    = "The Document Title"        # shown as the EPUB H1 / title page
SUBTITLE = "Optional subtitle"         # optional
CONTEXT  = "One orienting sentence."   # printed in italics under the title; keep it factual

GARBLE_THRESH = 0.74   # a page below this dict-validity is dropped (facsimile/map/blank). Lower it (e.g. 0.6)
                       # for a rough scan where real pages score low; raise it for a very clean scan.

DROP_PAGES = {1, 2, 3} # explicit page numbers to skip: covers, blank dividers, pure-footnote/biblio pages
KEEP_PAGES = set()     # pages to force-keep even if they score below GARBLE_THRESH (a sparse but real page)

CHAPTERS = [           # THE important part: order, headings, and which pages belong to each.
    ("Summary",       [(5, 7)]),         # 1-based, inclusive
    ("Introduction",  [(8, 20)]),
    ("The Build-Up",  [(21, 60), (63, 64)]),   # a chapter can span several ranges
]

EXTRA = [              # per-document regex surgery (structural fixes only)
    # (re.compile(r"as small as possible\. II\. Program"), "as small as possible.\n\nII. Program"),
]
```

How to fill `CHAPTERS`: read the OCR'd contents/outline page and the first line of each section. Use the document's own
section titles, normalized for OCR ("Iv."->"IV."). Get the page ranges from where each section actually starts and ends in
the OCR (the page files are `p-NNN.txt`, 1-based). Capturing the outline now also lets you verify coverage at the end.

`EXTRA` entries are `(pattern, replacement)` where `pattern` must be a **compiled** regex (`re.compile(...)`), because the
assembler calls `pattern.sub(replacement, text)`. Use them for structural fixes: re-splitting a merged heading, folding a
quoted list item into prose, or deleting a table block and inserting its one-sentence summary. Keep table-deletion anchors
tight (see failure mode 3 in fast-route.md). The source author's punctuation, including em-dashes, is preserved as-is; this skill
produces material to read, so it does not rewrite the original's punctuation.

## whitelist.py - legitimate words the dictionary lacks

When the spell-gate flags a token that is genuinely correct, add it to `scripts/whitelist.py`:

- `REAL` - real English words/compounds the stem list misses (`nationbuilding`, `counterinsurgency`).
- `BRITISH` - Commonwealth spellings (`colour`, `programme`).
- `MISC` - everyday abbreviations/units.
- `PROJECT` - **per-document** proper nouns, place names, and domain acronyms. This is the block you grow most.

See `examples/whitelist-extension-example.py` for how a real project filled `PROJECT` with era-specific names and terms.
Only whitelist tokens that are actually correct; never whitelist garbage to silence the gate.

## fix_<id>.py - this document's spellings (optional)

A per-document fix module looks exactly like `fix_common.py`:

```python
WORD  = { "Westmorelend": "Westmoreland", "Sihanoukville": "Sihanoukville" }
PHRASE = [ ("literal wrong", "literal right") ]
REGEX  = [ (r"Viet[\s-]*nam", "Vietnam") ]
```

Pass it as the 5th argument to `build_doc.sh`. Use it for proper nouns and recurring garbles unique to this document; leave
universal misspellings in `fix_common.py`.

## Iterating

1. `build_doc.sh WS spec.py outbase outdir [fix_id.py]`
2. `spell.py outbase.md` -> work the lowercase list to empty (whitelist names, fix errors).
3. `proofread.py outbase.md` -> HARD to zero; eyeball advisories.
4. Read each chapter; verify coverage against the outline.
5. Found a problem? Add the fix to the right file (per the decision guide in `ocr-fix-patterns.md`) and go to 1.

Never hand-edit the generated Markdown; every fix belongs in spec/whitelist/fix so it is reproducible.
