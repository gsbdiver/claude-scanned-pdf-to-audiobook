# The fast route: machine conversion without page-by-page proofreading

The pipeline of versions 2 to 3.1. Use it when the user wants something quickly, wants many documents done in bulk, or does not want
to spend the usage that proofreading takes. The one volume measured, IV.C.7.a, reached 0.8 errors per 1,000
words (A-) with two-reader fusion (`prep_pages.py`); rough scans will do worse. Run `disagree.py` and `stray.py` on the result: they find most of what
is left for almost no cost. Say which route was used, and the measured grade, when you deliver.

If `prep_pages.py` was run, copy its fused drafts in place of the plain OCR before stage 4: `cp WS/draft/*.txt WS/pages_txt/`.

## Core principle: accuracy over everything

This skill must never invent text. Every repair it makes is **constrained** so it cannot hallucinate words:

- **`fuzzfix.py` only accepts a correction when exactly one candidate is a real dictionary word.** It tries single-position
  character swaps from the known Tesseract confusion set (a<->e, m<->n, the "w"->vl/vr family, etc.). If zero or more than
  one swap yields a real word, it changes nothing. It can never turn a non-word into a *guess*; only into the one
  unambiguous real word. It leaves any token that starts with a capital alone, so a name is never rewritten into a
  dictionary word.
- **`wordfix.py` whole-word fixes are keyed on non-dictionary tokens only**, `\b`-anchored, so a correctly spelled word can
  never be altered.
- **Never invent or "correct" a digit.** A statistic, date, or quantity that OCR'd unclearly is flagged, not guessed.
  ("(original figure unclear)") A wrong number read aloud as fact is the worst possible failure.
- **When a reading is genuinely unrecoverable, flag it inline** rather than fabricate: "(original text unclear at this point)".
- **Summaries of tables and charts must describe only what the source actually shows.** If the OCR of a figure is too
  fragmentary to know what it depicted, say that, do not invent a trend.

When you are unsure, prefer flagging over guessing, and tell the user in your closing note.

## Decision posture

Decide, do not ask. Strong preference for zero questions per document; the reader would rather you work harder and longer
than be interrupted. When the correct reading of an OCR artifact is obvious from context, fix it without asking. Spend real
reasoning before considering a question; almost every artifact resolves with context. If a question is truly unavoidable,
show only the specific snippet, frame it concretely ("Page 47 has 'an @ settlement acceptable to us'; context strongly
suggests 'a settlement'. Confirm or override?"), and batch unrelated questions into one message. Never ask the user to
proofread a section; the proofreader pass is this skill's responsibility.

## Stages

Run these stages in order; later stages depend on earlier ones. All scripts live in `scripts/` and locate their siblings
automatically, so they can be run from anywhere. The one-shot orchestrator is `scripts/build_doc.sh`; the individual scripts
are documented so you can re-run any single stage.

### 0. Dependencies

Needs `tesseract` and `poppler` (for `pdftoppm`, `pdfinfo`, `pdftotext`), Python 3, and a hunspell English dictionary.

- macOS: `brew install tesseract poppler hunspell`
- Debian/Ubuntu: `apt-get install -y tesseract-ocr poppler-utils hunspell-en-us`

`lexicon.py` finds the dictionary automatically in the usual Linux/macOS locations; if yours is elsewhere, set
`PPTTS_DICT_DIR` to the folder containing `en_US.dic`/`en_US.aff`. If no dictionary is found, `lexicon.py` exits with install
instructions.

### 1. Triage: does the PDF already have a usable text layer?

Run `scripts/textcheck.py <pdf>` first. Many scans carry an embedded text layer; sometimes it is clean (born-digital, or a
good prior OCR) and sometimes it is junk. The script samples the whole layer, scores its dictionary validity, and prints a
verdict:

- **little/no embedded text** -> image-only scan; OCR it (stage 2).
- **clean text layer (>= 93% valid)** -> extract with `scripts/textlayer.sh <pdf> <workspace>` (fast, no OCR; it writes the
  same `pages_txt/p-NNN.txt` layout the OCR driver does) and skip Tesseract; still run the spell-gate.
- **text layer too corrupted** -> OCR it; the embedded text would only fight you. On rough archival scans this is the common case.

When in doubt, OCR. Tesseract at 300dpi is consistently cleaner on degraded scans than a bad embedded layer.

### 2. OCR (image-only or corrupted-text-layer PDFs)

`scripts/ocr_driver.sh <pdf> <workspace> [budget_secs] [parallel]` renders each page to a 300dpi PNG with `pdftoppm` and OCRs
it with Tesseract (PSM 1, full-page auto-segmentation), writing `workspace/pages_txt/p-NNN.txt`. It is **resumable and
time-bounded**: it processes pages until the budget elapses, skipping pages already done, so you call it repeatedly until all
pages exist. This matters in a sandbox with a per-command time cap; loop it:

```
WS=work/mydoc
until [ "$(ls "$WS"/pages_txt/*.txt 2>/dev/null | wc -l)" -ge "$(pdfinfo doc.pdf | awk '/^Pages:/{print $2}')" ]; do
  bash scripts/ocr_driver.sh doc.pdf "$WS" 40 4
done
```

Never re-OCR the whole document to test a downstream fix; OCR once to disk, then iterate on assembly and cleaning.

### 3. Structural map and the per-document SPEC

Skim the OCR'd pages and identify what each contains: front matter (title pages, summary, table of contents, chronology),
body sections, footnotes, appendices, and any non-prose pages (tables, charts, maps, photo plates). Capture the document's
own outline (most have a contents page) so you can verify section coverage at the end.

Encode this as a tiny **`spec.py`** (the only per-document file you normally write). See `examples/spec-template.py`:

```python
TITLE    = "The Document Title"
SUBTITLE = "Optional subtitle"
CONTEXT  = "One sentence of orienting context, read on the title page."
GARBLE_THRESH = 0.74          # pages scoring below this dict-validity are auto-dropped (facsimile/maps/blanks)
DROP_PAGES = {1, 2, 3}        # explicit pages to skip (cover, blank dividers, pure footnote pages)
KEEP_PAGES = set()            # pages to force-keep even if they score low (e.g. a sparse but real page)
CHAPTERS = [                  # 1-based, inclusive page ranges; this defines order and headings
    ("Summary",      [(5, 7)]),
    ("Introduction", [(8, 20)]),
    ("The Build-Up", [(21, 60)]),
]
EXTRA = [                     # per-document regex fixes (heading re-splits, map summaries)
]
```

Section-heading OCR is unreliable ("Iv." for "IV.", "TI." for "II.", "Vv." for "V."). Normalize these in `EXTRA` or in the
chapter titles you write. Briefly note the detected structure to the user in one or two sentences, then proceed; do not pause
for confirmation.

### 4. Assemble (`ppasm.py`)

`scripts/ppasm.py spec.py <workspace> out.md` reads the pages named in `CHAPTERS`, drops non-transcribable pages, cleans each
line, rejoins hyphenated line breaks, reflows paragraphs, strips footnote-reference numbers, applies your `EXTRA` rules, and
writes a Markdown document (`# TITLE`, `*CONTEXT*`, then `## Chapter` sections). Its garbage detection works at three levels,
all designed to remove noise without losing real prose:

- **Page level:** a page whose dictionary-validity ratio is below `GARBLE_THRESH` (default 0.74) or that has fewer than ~15
  tokens is dropped as a blank, a map, or a facsimile/photostat that cannot be transcribed. These are exactly the pages you
  will summarize in one sentence instead (stage 6).
- **Line level:** a line that is *overwhelmingly* non-words (a caption strip, photostat noise) is dropped. The threshold is
  deliberately conservative so real prose carrying a few scan typos **survives to be repaired** by stage 5. An unknown
  capitalized token (LeMay, Saeed, McGARR) does not count against the line, so a sentence of names survives.
- **Token level:** an unknown lowercase token is scrubbed only when it is garbage-shaped: 4+ repeated characters, no
  vowel at all (common no-vowel abbreviations such as https and kts are whitelisted), internal capitals that are not a
  join of real words, or 4+ vowels in a row. Never scrubbed: real words and whitelisted names; any token containing a
  digit, and any letter group joined to one (1965, 184,300, 17th, B-52s, M16A1, 220743Z, and a misread 184,3O0 or
  184,lll too, kept whole so it can be checked); any token that starts with a capital (LeMay, GVN, XXXXX); joins of
  real words (theAir, wouldnotbecome); long words (decentralisation); accented words. Text-layer ligatures are expanded
  first (the fi ligature in "first"), and a spurious mid-word space is closed only when the joined form is a real word
  and the second part is not a capitalized word (Da Nang stays two words). Unknown survivors go to the spell-gate
  (stage 7); suspicious figures go to the proofread advisories (stage 9). Deleting is invisible to every later gate,
  so the scrub deletes only lowercase noise.

### 5. Generic and per-document OCR repair

Three deterministic, reproducible passes (the orchestrator runs them for you):

1. **Per-document fixes** (optional): if you wrote a `fix_<id>.py` with `WORD`/`PHRASE`/`REGEX` for this document's proper
   nouns and recurring garbles, `wordfix.py out.md fix_<id>.py` applies it first.
2. **Generic fixes:** `wordfix.py out.md scripts/fix_common.py` applies universal misspellings (goverment->government,
   atthe->at the, selfdetermination->self-determination) and line-break rejoiners (organi-zation->organization).
3. **Dictionary-validated fuzzy correction:** `fuzzfix.py out.md` repairs systematic single-character Tesseract confusions,
   accepting a fix only when exactly one candidate is a real word (see "Core principle"). It skips capitalized tokens, so
   a misspelled capitalized word shows up in the spell-gate's Capitalized list with fuzzfix's suggestion beside it
   (Secrelary->Secretary?); apply a right one in the per-document fix module, never to a name. Then
   the generic pass is run once more to catch words that fuzzfix just made joinable.

Most single-character confusions are handled here automatically and generically; do **not** hand-list them. Reserve
`fix_common.py` for true cross-document misspellings, and per-document `fix_<id>.py` for names and document-specific garbles.

### 6. Non-prose content: summarize, never transcribe

This is what makes the output *listenable*, and the reader specifically wants it. For every table, chart, graph, map, form
shell, or photo/figure, write a **one- or two-sentence prose summary** that conveys what a sighted reader would absorb, and
drop the raw OCR of it. Pages that are wholly non-prose are auto-dropped in stage 4; insert the summary in `EXTRA` (anchored
to the surrounding text) or directly when hand-curating. Examples:

- "A table compares US and South Vietnamese combat sorties by month from April to June 1965, rising from about 3,600 to 4,800."
- "A graph shows troop strength climbing from roughly 10,000 advisers in early 1964 to about 180,000 by the end of 1965."
- "A map of the northern region marks the major bases and the principal infiltration routes."
- "The original has an outline shell here listing items by number with no descriptive text; it is referenced elsewhere and is omitted."

If a figure's OCR is too fragmentary to know what it showed, flag it rather than invent: "(The original contains a table of
casualty figures by province; it is omitted because the scan is not clear enough to summarize reliably.)" Never transcribe a
column of numbers, never leave a stranded axis label, never leave empty parenthesized enumerations. See
`references/non-prose-summarization.md`.

If the document has a **chronology** worth keeping as a chapter (rather than one-sentence summary), hand-curate it from the
page images into dated prose entries; do not trust column-OCR. See `examples/sample-chronology.md`.

### 7. The spell-gate: drive non-words to zero

`scripts/spell.py out.md` is the objective quality gate. It prints the non-word count, the percentage, the approximate grade,
and three grouped lists:

- **ALL-CAPS** - usually acronyms; legitimate ones go in the whitelist.
- **Capitalized** - usually proper nouns and sentence-starts; legitimate names go in the whitelist, misspellings get a
  per-document fix.
- **Capitalized, OCR-noise shapes** - capitalized tokens with a junk shape (TlIE, CONFIDENTlAL, Aeeae); usually noise,
  occasionally an unusual real name. Check the page, then fix or whitelist.
- **lowercase** - *this is where real OCR errors live.* Drive this list to empty.

For each lowercase non-word: if it is a real word the bare dictionary lacks (a compound, a British spelling) or a correctly
spelled name, add it to `scripts/whitelist.py` (the `PROJECT` block is for per-document names). If it is an OCR error,
fix it - first see whether fuzzfix should have caught it (maybe the confusion pair is missing), otherwise add it to
`fix_common.py` (if cross-document) or your per-document `fix_<id>.py`. **Re-run from stage 4** and re-check. Iterate until
the lowercase list is empty. **Never hand-edit the Markdown**; hand edits do not survive regeneration and they hide the bug.

### 8. Build the EPUB

`scripts/build_epub.py --md out.md --out final.epub` produces a valid EPUB 3: a title page, then one chapter per `##`
heading, with simple, clean typography (Apple Books applies its own). `--title`/`--subtitle` override the defaults taken from
the Markdown.

### 9. Proofread gate, then read

`scripts/proofread.py out.md` is a **pre-ship gate**, not just a linter: it exits non-zero on hard defects so you can wire it
into the build. It separates:

- **HARD checks (block ship):** classification/declassification leaks, in-body footnote markers, stray `@`/`{`/`|`/cent-sign
  artifacts, camelCase joins, malformed Roman/Corps numerals, line-shaped table remnants (a digit-heavy line that is not
  a sentence), and **empty or
  suspiciously short sections** (this one catches the worst failure mode: a heading merged into the previous paragraph so a
  whole section was misfiled). Drive HARD to zero.
- **Advisory checks (review, do not auto-block):** dangling fragments, orphan lines, dense-number paragraphs and digit-heavy
  sentences that are usually fine aloud but occasionally a reflowed table, **figures to verify** (shapes OCR produces, such
  as 184,3O0, l965, 4;503, 19305), and **bare footnote markers** (a number just after sentence punctuation, e.g.
  "campaign. 147"; strip a document's markers with an `EXTRA` rule). Eyeball each.

Then **read each chapter end to end.** Check that dates and figures survived; on a rough scan compare each figure with the
page image and flag an unclear one "(original figure unclear)" rather than guess. The gate cannot judge meaning: content
filed under the wrong section, a quoted list promoted to a heading, a summary that misstates a table, a passage that needs
rebuilding from the page image. When you find a problem, add the fix to the appropriate module and re-run from stage 4.
Verify section coverage against the document's own outline. Spend real time here; this pass is what turns a mechanical B+
into an A.

### One-shot orchestration

`scripts/build_doc.sh <workspace> spec.py <outbase> [outdir] [fix_<id>.py]` runs stages 4-8 in order (assemble -> per-doc
fixes -> generic fixes -> fuzzfix -> generic fixes -> build EPUB) and prints the spell count, word count, and the proofread
gate result. Use it for each iteration; then run stage 9's human read.

## Alternate path: polishing an EXISTING EPUB in place

When the user already has an EPUB (perhaps an earlier, rougher conversion) and wants it improved **without** re-OCR and
without disturbing its chapter/nav/CSS structure, use the in-place polisher:

```
python3 scripts/epubpolish.py input.epub output.epub
```

It edits only the text nodes inside each XHTML file (never tags, `<head>`, `<style>`, or `<script>`), applying the same
generic fixes, junk-scrub, fuzzfix, and footnote-reference stripping. Source punctuation, including em-dashes, is left
as is; entities are decoded before polishing and &, <, > re-escaped after, so no letter beside one is rewritten. To
measure an existing EPUB first, `scripts/epub2md.py input.epub tmp.md` extracts its text in spine order so you can run
`spell.py`/`proofread.py` on it.

## How the auto-corrector works (so you can extend it safely)

`fuzzfix.py` holds a list `CONF` of confusion pairs `(a, b)` meaning "the scanner sometimes turns *a* into *b*." For an
unknown token it tries replacing each occurrence of each `a` with its `b` (and the reverse pairs are listed explicitly), and
keeps the result **only if exactly one of all candidates is a real word.** This is why it cannot hallucinate: ambiguity ->
no change. If you discover a new systematic confusion on a given scanner (say it renders "w" as "vv"), add the pair to
`CONF`; it then helps every document. `lexicon.py` builds the dictionary once (expanding hunspell affix rules to ~165k
surface forms) and is the single source of truth for `known()`, shared by `fuzzfix`, `spell`, and the assembler, so all three
agree on what a real word is. `whitelist.py` adds legitimate tokens the bare dictionary lacks.

## Known failure modes

Each was learned the hard way on real multi-volume runs. Watch for all of them from the first document.

**1. Heading merged into the previous paragraph (the worst one).** When header/classification stripping removes the blank
lines around a heading, reflow glues it to the prior paragraph (`...as small as possible. II. Program No. 3`), the splitter
never sees it, and that section's contents get filed under the wrong chapter, sometimes leaving an empty section. *Symptom:*
a chapter that abruptly contains the wrong material, or an empty/short section. *Fix:* an `EXTRA` rule that re-splits the
heading onto its own line, anchored to the preceding sentence's last words. *Prevention:* verify section count against the
outline (stage 3), and trust the gate's empty/short-section check.

**2. Quoted enumerations falsely promoted to headings.** Documents quote memos containing their own lists ("I. Direct
Support...", "Q. What is...", "A. US Army..."). The splitter mistakes these for real headings and misfiles everything after
them. *Fix:* fold the offending item back into prose with an `EXTRA` rule anchored to its distinctive opening words. Keep
numbered sub-items ("1. 2. 3.") as inline paragraph lead-ins; never promote them.

**3. Over-matching table/figure regex eats a whole section.** A summary rule written as `TITLE.*?END` with `re.DOTALL` will,
if the title or end phrase repeats, run from the first title to the *far* end phrase, deleting everything between (this once
removed ~141k characters). *Fix:* give every `.*?`+`re.S` rule a tight, nearby end anchor; when a phrase repeats, write a
separate rule per instance. After adding such a rule, confirm the body length did not drop by more than the figure should
account for.

**4. Tables/citation tails surviving as number-soup.** A table the summary missed survives as a dense run of bare numbers,
often with a trailing source/footnote tail. *Fix:* extend the summary's end anchor to swallow the whole block; the gate's
dense-number and classification checks flag what remains.

**5. Footnotes bleeding into the body.** A whole footnote (not just its marker) lands between two body sentences, introduced
by a stray "/". *Fix:* a `re.S` rule from its opening words to its closing words, then tidy the join.

**6. Pipeline-ordering fragility.** Fixes run in passes and the text is in a different shape in each. Prefer simple, global,
idempotent rules for one-off garble over fragile context anchors, and verify a fix fired by re-grepping the output rather
than assuming.

**7. Terminology that looks like an OCR error but is not.** Odd-looking numbering or names may be the document's genuine,
correct terminology. Confirm against the document's own usage (or an external source) before "fixing" it.

**8. Silent loss or rewriting of real tokens (fixed in 3.1).** The 3.0 token scrub deleted every multi-digit number,
ordinal and decade (1965, 184,300, 17th, 1930s, B-52s), dictionary-unknown acronyms (GVN, DRV), CamelCase names (LeMay,
DaCosta) and joins of real words, before the spell-gate could see them; fuzzfix rewrote some surviving names
(Harkins to Harking) and the de-spacer glued spaced names together (Viet Cong to VietCong). Both gates passed while
the text read "troop strength reached ,, up from ,". The lesson: a deletion or rewrite is invisible to every gate, so
when a token might be real, keep it and flag it. *Prevention:* run `python3 scripts/selftest.py` after any change to
ppasm.py, fixlayer.py, fuzzfix.py, epubpolish.py or the advisories, and spot-check that the years in `pages_txt`
appear in the output. Rebuild any EPUB made with 3.0.

## Notes on common document types

**Declassified government documents** (memoranda, cables, reports): heavy classification stamps (strip aggressively),
slash-style footnotes ("23/"), Roman-numeral sections with lettered subsections, frequent chronologies (hand-curate),
facsimile letters and photostats (auto-dropped, then summarized). OCR-prone proper nouns belong in a per-document fix module.

**Books and journal articles:** running heads and page numbers to strip, footnotes at page bottom or article end, statistical
tables to summarize, occasional Greek/math that usually does not matter for listening.

**Reports with heavy graphics:** most figures and charts become one-sentence summaries; decorative cover art is skipped;
executive summaries are usually the most listenable part and a good thing to lead with.

## Changes since 3.1

`ppasm.py`: a running "TOP SECRET - Sensitive" line in any mix of capitals is dropped but a speaker named "SECRETARY RUSK" is not; margin
junk is trimmed page by page; a page that ends mid-sentence runs on into the next instead of starting a paragraph; a compound broken at
a line end keeps its hyphen when both halves are words and the join is not; footnote marks in the middle of a line are removed.
`proofread.py`: editors' brackets around real words, such as [him], are no longer flagged. `build_epub.py`: numbered sections (####),
quoted documents (> ), a nested contents list and --author.
