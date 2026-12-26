# Proofreading a typed report against its page scans

The text will be read aloud as an audiobook, so a wrong word or number matters. You are the careful human proofreader.

For each page N in your range (3-digit, e.g. 019):
1. Read the two page images: `WS/img/p019a.jpg` (top half) and `WS/img/p019b.jpg` (bottom half). They overlap by a few lines.
2. Read the machine draft: `WS/draft/p-019.txt`. It is mostly right but has misread words, figures and punctuation, and some lines may be out of order or missing.
3. Write the corrected page to `WS/clean/p-019.txt`, straight away, before going on to the next page. Batch the reading (several pages' images and drafts in one message) but write one file per page.

**The page image is the authority.** Compare word by word, and every figure digit by digit: dates, sums, percentages, tonnages, sortie counts, message numbers. Do not paraphrase, modernize, shorten or complete anything from memory, even where you know the document or the speech quoted. If the page says something odd, keep it.

## What to leave out
- The declassification lines, "TOP SECRET - Sensitive", page numbers, stamps, handwriting. In a printed book: the running head, notes in the margin that only name the subject, the printer's marks at the foot of the page.
- Footnote reference marks: underlined numbers followed by a slash, such as `39/` or `112a/`, raised numbers and stars, and numbers in brackets that point to a list of sources, such as `(3; 12)` or `[4, 7-9]`. (Footnote text at the bottom of a page, if any, is kept: see below.)

## Format of the page file (plain text)
- One paragraph per line, a blank line between paragraphs. Join the typed lines. Rejoin words hyphenated at a line end; keep the hyphen only where the word is really hyphenated (`large-scale`).
- Paragraphs that are indented quotations or excerpts from another document start with `> `. Each quoted paragraph gets its own `> `.
- Headings: `## ` for the chapter title (V. THE LONG ROAD ...), `### ` for lettered sections (A. ...), `#### ` for numbered sections (1. ...). Only the report's own headings; headings inside a quoted memo or outline stay ordinary `> ` paragraphs. Copy their words as printed.
- Each list or outline item is its own paragraph, with its number or letter as printed. In outlines, do not try to show indentation.
- If the page's first paragraph continues from the previous page, start the file with `<<`. If its last paragraph runs on to the next page, end it with `>>`. If the last word is split across the page break, write the first part with its hyphen followed by `>>`.
- The typewriter had no square brackets, so editors' notes are typed or drawn as slashes, like `/sic/` or `/McNaughton/`: write them with square brackets, `[sic]`. Words underlined for emphasis are written plainly. Text struck out on purpose but kept as part of the exhibit: write `[struck out: ...]`.
- Tables: write `[[TABLE]]`, then each row as one line with cells separated by ` | `, then `[[SUMMARY: one or two plain sentences saying what the table shows, with its key figures]]`, then `[[END TABLE]]`. Maps and charts: `[[FIGURE: one sentence]]`.
- Footnotes printed at the foot of the page with an asterisk: `[[NOTE: text]]` placed after the paragraph they belong to.
- Dots as printed: `...`. Dashes: `--`. Straight quotes `"` and `'`.
- A word you cannot read with confidence: your best reading inside `[[? ]]`, e.g. `[[?Thakhek]]`.

## Typist's slips
Keep the text as printed, but log each clear typing error in the original (not in the draft) by appending one JSON line to `WS/clean/typos-START.jsonl`, where START is your first page number: `{"page": 19, "printed": "rightest", "meant": "tightest", "context": "under the rightest of restrictions"}`. Only clear slips, not period spelling or style.

## Before you finish
Check that every page in your range has a file and that no paragraph at a page's top, bottom or overlap was dropped or doubled. Do not start other agents. Your final message: pages done, the `[[? ]]` spots, and any page with a layout problem, in under 120 words.
