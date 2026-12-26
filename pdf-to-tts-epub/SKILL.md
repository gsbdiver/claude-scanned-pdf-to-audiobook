---
name: pdf-to-tts-epub
description: >-
  Use whenever the user wants to convert a scanned PDF (declassified documents, archival reports, National Archives scans, old books,
  anything that is a picture of a page rather than searchable text) into a clean EPUB for listening, or into a recorded audiobook.
  Triggers on phrases like "convert this PDF so I can listen to it," "make this an EPUB for Apple Books," "OCR this into an
  audiobook," "read this book to me," or "make this listenable," and on repairing or grading an earlier conversion. Optimized for
  LISTENING, not verbatim transcription: it drops what breaks audio (footnote numbers, classification markers, scan noise) and
  replaces tables, charts, maps and figures with spoken summaries. Covers page-by-page proofreading against the page images, a
  measured accuracy grade, and narration with chapters. General-purpose across any subject matter. Use even when phrasing is casual.
---

# Scanned PDF to book you can listen to

Version 5.1 (2026-12-25). Proven on all 49 volumes of the Pentagon Papers: 8,291 scanned pages, 2.6 million words, 317 hours of audio. In blind audits of 734 pages (256,762 words) no
word differed from the page; the first conversions of the same scans, made with the fast route of an early version, had 41 wrong words in 1,000 (median). New in 5.1: the skill was tried on things it was not made for, and what failed is mended: the rules of narration on twelve other
books (novels, history, science, economics, philosophy, two technical reports; 1.4 million words), the preparation of pages on old printed ones, among them brown paper on which the machine had read nothing.
Earlier versions: `references/history.md`.

What is proven where: the whole way from scan to sound on typed American government documents of the 1940s to 1960s. The narration also on the text of those twelve books, and on a short recording from eight of them
(821 words, none said wrongly). The scan side of printed books only on two pages. A sheet with many columns, such as a newspaper, has to be cut into its columns first. Never tried: long s, Fraktur, handwriting,
mathematics, languages other than English. Tell the user so, do a few pages first, and measure them.

The reader is listening, often while driving or walking. A footnote number read aloud stops comprehension, a stamp in mid-sentence
jars, a table becomes word salad, and a wrong year is simply believed. The job is text that flows as speech and says what the page says.

## Choose the route

| | Proofread route (standard) | Fast route |
|---|---|---|
| How | two machine readings fused, then every page checked against its picture, then a blind audit | OCR, dictionary repair, spelling gate |
| Result | A on 49 volumes of 49, among them faint carbons, telegrams and newspaper columns | A- at best: 0.8 wrong words per 1,000 on the one volume measured, a readable typescript |
| Cost | about 23,000 tokens a page with helpers | small |
| Use for | anything the user will listen to or read from start to finish | bulk or quick conversions; the user asks for speed or low usage |
| Guide | `references/proofread-route.md` | `references/fast-route.md` |

The proofreading itself can be done by an agent somewhere else, on another computer or budget, with zips of pictures and drafts: `references/kits.md`. Or by scripts with an API key, two independent readings
of every page and a decision wherever they differ: `references/api-route.md`. If the user has API credit, that is the best way we know: as good as the standard route (15 of the 49 volumes), minutes instead of hours, 6 to 7 cents a page.

Two kinds of volume need more than the standard joiner. One that reproduces cables, letters and memoranda one after another:
`references/documents.md`. A report whose numbered footnotes say things worth hearing: "Footnotes" in `references/proofread-route.md`.

State the cost of the proofread route before a long document and get a yes before starting helper agents; without them, proofread the
page images yourself in batches. Otherwise decide, do not ask: questions about single words are yours to settle by looking.

## The work, in order

1. **Prepare.** `scripts/prep_pages.py doc.pdf WS` makes page images, both machine readings, fused drafts and half-page pictures. It evens out brown or shadowed paper for the machine and is
   resumable. Read the contents page; note body pages, endnotes, dividers, and the document's own chapters and sections.
2. **Proofread** every body page against its picture, with `references/proofreader-brief.md` as the instructions.
3. **Check the proofreaders.** `scripts/check_pages.py WS`; settle its list with `scripts/crop_lines.py`.
4. **Join.** `scripts/join_pages.py WS book.md --body ... --title ...`; correct the original's typing slips as plainly meant and keep the log. Then `scripts/arrived.py book.md WS/clean`: every logged slip
   carried over, no table without its description, no note in the way of a quotation.
5. **Gates.** `scripts/coverage.py`: every page of the scan is in the book. `scripts/spell.py`, `scripts/proofread.py`, `scripts/stray.py`:
   every unknown word a real name or term, no stamps or footnote marks, no stray signs, headings equal to the document's own outline.
   Passing says nothing about accuracy; step 6 does.
6. **Grade.** `scripts/pick_audit.py`, a blind transcription (`references/auditor-brief.md`), `scripts/grade.py`. Details and the scale:
   `references/measured-grade.md`. Grade the version being replaced too, so the user sees the difference.
7. **Build.** `scripts/build_epub.py --md book.md --out book.epub --author "..."`. Open it and look at a chapter and the contents list.
8. **Record**, if the user wants audio: `references/narration.md`. Read the text as it will be spoken, and let a second reader do it too, before the voice starts.
9. **Replace and file.** Move the old version to the archive folder under a dated name, put the new one in its place under the same name,
   and keep `book.md`, the slips log and the audit key with it.

## Rules that do not bend

- **Never invent text.** The page image is the authority. Nothing is completed from memory, however famous the memo or speech.
- **Never guess a figure.** An unclear number is looked at again, enlarged; if it stays unclear it is flagged, "(original figure unclear)".
- **A deletion is invisible to every later check**, so scripts keep and flag what might be real. Versions before 3.1 deleted years, troop
  figures and acronyms before the spelling gate ran, and both gates passed. Rebuild anything made with them.
- **Summaries of tables and maps say only what the original shows**, in one or two sentences with the key figures
  (`references/non-prose-summarization.md`).
- **The original's own words stay**, odd period spelling included. Only clear typing slips are corrected, and logged.
- **Report the grade you measured**, with the size of the sample, and what is still doubtful. An honest B is worth more than a claimed A.
  Some scans (faint carbons, multi-generation photostats, handwriting) cannot reach A; say so and why.

## What an A sounds like

No classification markers, stamps or footnote numbers anywhere. No fragments at page breaks. Each table, chart and map as a sentence or
two. Quoted documents set apart (`> ` in the Markdown, indented in the EPUB, a longer pause in the recording). Sections in the
document's own order under its own headings. Source punctuation kept, dashes included.

## Mistakes already made, so they are not made again

1. Trusting the spelling gate: it gave A- to a book with 13 errors in every 1,000 words, and "every token is a real word" missed
   "in the South 4s more favorable", "211 of which" for "all of which", and about 90 other slips in one chapter.
2. Filters that match a word inside a name: a rule that dropped lines containing SECRET also dropped "SECRETARY RUSK".
3. A heading glued to the paragraph before it, so a whole section is filed under the wrong chapter. Compare headings with the outline.
4. Doubled text: a page scanned twice and read twice, a paragraph the software doubled at a page break, a sentence the typist really
   typed twice. They look the same in the text; only the picture tells them apart.
5. In narration, waving a transcription difference through as noise. "The GVN GVN in disarray" was a real fault in 49 sentences of one
   book, and one of them lost a "not". Every TWICE, NUMBER and LOST line of `listen_back.py` gets an answer.
6. Telling the user a book was clean because the gates passed. Say what was measured.
7. Grading a whole book from a sample that missed its worst part: Volume IV.C.7.a measured A- on 12 pages, but its three-column
   chronology, drawn by none of them, had about four slips in every 1,000 words (all corrected since; a new sample with three
   chronology pages found none). Put at least one page of every kind (table,
   chronology, cable, carbon copy) in the sample, and grade an odd section on its own.

8. Losing whole pages. A first conversion of IV.C.7.a had dropped four pages of 192 and passed every gate, since a dropped page leaves a
   smooth join and no wrong word. `coverage.py` looks for the wording of each page in the finished text.

9. Letting a voice pause inside a name. Sentences were cut after "Mr." and after initials ("Mr. | Johnson", "R. | W. Komer") in about 30
   places of a finished recording, and nothing in a transcription shows a pause. Read the cut sentences, not only the words.

10. Footnote lists without a heading on the page. In IV.C.6.b two of five stood in the text as paragraphs, and notes were read at the marks of another chapter. Every gate had passed.
    `scripts/api/join/marks.py` compares marks and lists; `stray.py` showed them because of all the "op. cit.".

11. What a sample cannot show. After 49 clean audits a search of the finished texts found two tables that the join had dropped and 40 logged typing slips nobody had carried over. An audit compares words that are there;
    `arrived.py` and `coverage.py` look for what is not.

12. Second readers after the recording instead of before it. In each of two dozen volumes, many of which had passed every listening test, they found 9 to 200 places where a listener is misled, nearly always a bracket, a dash or a
    quotation mark that had become a comma. Before the voice speaks they cost ten minutes, afterwards hours.

More, with fixes, in `references/fast-route.md`.

## Improving an existing book

- Another conversion of a scan you have: `prep_pages.py`, then `disagree.py` and `stray.py`, then read it through once for sense
  (both machines can agree on a wrong word), settle doubts with `crop_lines.py`, mark quotations with `indent.py`, grade.
- Only an EPUB, no scan: `scripts/epubpolish.py in.epub out.epub` (`references/polishing-existing-epubs.md`).

## Delivery

Give the EPUB (and audio) first, then in a few lines: what was made, the measured grade with its sample, and anything left in doubt.
Keep the `.md` with the working files.

## What is in the folder

- **Proofread route:** `prep_pages.py` (uses `fuse.py`), `check_pages.py`, `crop_lines.py`, `join_pages.py`, `arrived.py`, `stray.py`, `disagree.py`, `indent.py`, `coverage.py`, `onesided.py`, `stars.py`, `pick_audit.py`,
  `grade.py`, `build_epub.py`. Volumes of documents: `documents/`. Footnotes and names in capitals: `notes/`. Proofreading elsewhere: `kit/`, `kit/join/`. With an API key: `api/`, and for the text after it `api/join/`.
- **Narration, `narrate/`:** text for the ear `forear.py`, `earswaps.py`; rules `say.py`, `everyday.py` (money, measures, titles, kings, old spelling: what ordinary books print), `cablese.py` (telegram shorthand), `sentences.py`, `grammar.py`, with `english_sounds.py`, `vietnam_names.py`, and their test `saytest.py`;
  the script `make_script.py`; checks before the voice `scriptcheck.py`, `soundcheck.py`, `hetero.py`, `nothinglost.py`, `firstused.py`, `pairs.py`, `changed.py`, `try_line.py`; the voice `render.py`, `worker.py`, `roll.py`, `pack.py`;
  the listener `listen_back.py` (uses `plain_words.py`), `smallwords.py`, `second_hearing.py`, `bit.py`, `hear.py`, `hearnew.py`, `lengths.py`, `holes.py`, `short_phrases.py`; the book `book.py`, `cover.py`, `chapcheck.py`, `chapnum.py`,
  `repair.py`, `delta.py`, `insert.py`.
- **Fast route:** `textcheck.py`, `ocr_driver.sh`, `textlayer.sh`, `ppasm.py`, `fixlayer.py`, `fix_common.py`, `wordfix.py`, `fuzzfix.py`, `build_doc.sh`, and shared by both: `lexicon.py`, `whitelist.py`, `spell.py`, `proofread.py`.
- **Existing EPUBs:** `epub2md.py`, `epubpolish.py`.

After changing ppasm, fixlayer, fuzzfix or epubpolish run `selftest.py`; after changing anything that decides how a text is spoken, `narrate/saytest.py`.

Needs: tesseract, poppler, a hunspell English dictionary, Python 3 with Pillow, numpy and rapidfuzz; narration has its own list.
References also include `pipeline.md`, `spell-gate.md`, `ocr-fix-patterns.md`, `customization-guide.md`, `batch-runbook.md` and
`proofreader-checklist.md` for the fast route. Examples of a spec, a table summary and a chronology are in `examples/`.
