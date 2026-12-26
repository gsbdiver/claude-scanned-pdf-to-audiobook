# Proofreader checklist

Two parts: the automated gate (`proofread.py`, which exits non-zero on hard defects) and the human read (judgment the gate
cannot do). Ship only when the gate's HARD list is empty, every advisory item has been eyeballed, and you have read the
chapters.

## Automated gate (`python3 scripts/proofread.py out.md`)

HARD checks (block ship; drive to zero):

- **Classification leaks** - "TOP SECRET", "SECRET", "CONFIDENTIAL", "FOUO", and "Sensitive" used as a classification.
- **Declassification stamps** - "Declassified per Executive Order...", "NND Project Number...".
- **Footnote references in body** - slash-style markers: "152/" after a sentence or on its own line, a lettered " a/ ",
  a mid-prose "23/". (A bare " 147" is the "Bare footnote markers" advisory below.)
- **camelCase joins** - a dropped space/period glued two words ("warEffort").
- **Malformed Roman numerals** - OCR-mangled section numbers.
- **Table remnants (line)** - a digit-heavy line that is not a sentence (a surviving table row).
- **Missing or misfiled sections** - an empty section, a "(Section text not located.)" placeholder, or a suspiciously short
  chapter body. This is the signature of the merged-heading failure; investigate every hit.

ADVISORY checks (review, do not auto-block):

- **Dangling page-boundary fragments** - a paragraph starting with a stray fragment ("ce. ...", "nd of June").
- **Orphan tiny paragraphs** - a one-line paragraph that may be a stranded label or header remnant.
- **Dense-number paragraphs** - usually a figure-list that reads fine aloud, occasionally a reflowed table. Confirm each.
- **Digit-heavy sentences** - a dated line such as "June 18, 1965: 27 B-52s, 30 tons."; confirm it is prose.
- **Figures to verify** - number shapes OCR produces (184,3O0, l965, 4;503, 19305). Check each against the page image;
  flag an unclear one "(original figure unclear)".
- **Bare footnote markers** - a number right after sentence punctuation ("campaign. 147", "incidents.23"). Strip a
  document's markers with an `EXTRA` rule; leave real page references and counts alone.

If HARD is non-zero, add the fix to `spec.py` `EXTRA`, `fix_common.py`, or the per-document fix module, and re-run
`build_doc.sh`. Never hand-edit the Markdown.

## Human read (per chapter)

The gate cannot judge meaning. Read each chapter and check:

- **Right content under the right heading.** Does each chapter actually contain its section's material? (Catches misfiling
  the gate's section check missed.)
- **Coverage vs. the outline.** Every section/subsection in the document's own contents page appears, in order, with body
  text.
- **Quoted lists not promoted to headings.** A memo's internal "I.../II..." or "Q.../A..." list should read as prose, not
  restructure the document.
- **Summaries are faithful.** Each table/chart/map summary states only what the source shows; no invented trend or number.
- **No fabricated readings.** Unrecoverable spots are flagged ("(unclear)"), not guessed. No invented digits anywhere.
- **Flow.** Paragraph breaks intact; no sentence sheared at a former page boundary; headings clean.
- **Quotations preserved** with their punctuation normalized.
- **Dates and figures present.** Years and figures survived assembly; on a rough scan each figure matches the page image
  or is flagged unclear.
- **Quotes balanced.** An unclosed quotation mark throws off everything after it.
- **No stutters.** No doubled words ("the the") and no phrase repeated across a former page boundary.
- **Lists still read as lists.** A numbered or bulleted list in the source stays itemized, not one run-on paragraph.
- **Names and foreign words** spelled as the source spells them (Da Nang, not Da Neng).

## Final sign-off

- `spell.py` lowercase group empty (grade A), or the true grade stated honestly with the reason.
- `proofread.py` HARD = 0; advisories all eyeballed.
- Chapters read; coverage verified against the outline.
- Deliverables (`.epub` + `.md`) written to the output folder, file sizes non-zero.
- Skim a chapter of the finished EPUB in Apple Books; the renderer can show spacing or heading problems the Markdown hides.
- Closing note states the measured grade (`measured-grade.md`) and any residual issues you could not resolve.
