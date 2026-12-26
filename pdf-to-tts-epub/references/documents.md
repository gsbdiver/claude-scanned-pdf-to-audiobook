# A volume made of original documents (cables, letters, memoranda, minutes)

Worked out on Pentagon Papers V.B.1 (89 pages, 38 documents of 1940 to 1945; no error in 5,067 audited words, none on four and a half more pages that someone else compared with the picture; about an hour from start to finished text). `scripts/documents/` takes the place of `check_pages.py`, `join_pages.py`, `coverage.py` and `grade.py`, because heading blocks, signatures, stamps and foot notes are neither text nor rubbish and several documents share a page. The rest (prep_pages, spell, stray, proofread, build_epub) is used as it is.

A typed study that quotes cables between its own paragraphs (VI.C.1 to 4) is not such a volume: the ordinary route fits it. There the proofreader writes a
cable's head as one `#### ` line and its text with `> `; or tags the header lines (`[[DOC:]] [[DATE:]] [[REF:]] [[SIGN:]]`) and all headings are then made in one
table, checked against the printed header lines by a script. Put the clock time last in an opening line ("Top secret. From Lodge. Received 5:22 A.M.").

## Order of work

1. `prep_pages.py scan.pdf WS`, then `python3 crop_type.py WS`: finds the block of type on each page and enlarges it in bands (`WS/zoom/p019-1.jpg`, ...). On a photographed book page the type fills half the sheet, and the skill's half-page pictures show it too small.
2. Contact sheets of all pages, eight to a sheet: which pages are blank or tabs, where the study's list of documents is, where each document begins, the kinds of page.
3. Brief: `references/documents-proofreader-brief.md` (put in the paths and the kinds of page). Every typed or printed word gets a place in the page file: body text plain, everything else on a line of its own with a tag (@head, @date, @class, @sign, @note, @omit, @file, @left). Nothing disappears without a trace, and the join decides later what is read out. Runs of 9 to 12 pages a helper, cut where a document begins; tell each what is special on its pages. The study's list of documents is proofread too: it becomes the summaries.
4. `python3 check_docs.py WS --pages ...` compares every page with both machine readings. BOTH and FIGURES: look at each on the picture (`find_crop.py`). OTHER: read down the list for small real words. NEITHER marks pages where the machines read little.
5. `python3 list_docs.py WS --body ... --contents ... --skeleton book.json` puts each document beside its entry in the study's list, paired by date, and writes a first plan. Go through every line of it against the pages (finished example: `examples/documents-book-plan.py`): heading, summary, opening line, foot notes. Then `python3 join_docs.py WS book.json out/book.md` joins the pages, corrects the typing slips, and writes "typing slips corrected.txt" and "left out.txt". It names under TO SETTLE every document, contents entry, note, heading word or slip that is not accounted for; that list must end empty.
6. `python3 ../arrived.py out/book.md WS/clean`: corrections that did not arrive, tables without a description (rows of `@table` are not read out: the page needs a `[Table: ...]` or `[List: ...]` that tells them; `join_docs.py` names the pages that have none). Read the whole text through. Gates: `spell.py`, `stray.py`, `proofread.py`. Not `coverage.py`: it looks for Tesseract's words, and on photostats Tesseract read next to nothing, so it reports half the volume as lost. Steps 4 and 5 do its work.
7. Grade: list the kinds of page in `kinds.json` (format at the top of `pick_strata.py`), which draws pages from every kind; blind transcription with `references/documents-auditor-brief.md`; then `grade_docs.py book.md WS/audit/key --slips "typing slips corrected.txt" --plan book.json`, and the same command with an older copy of the book grades that. It looks up every paragraph by itself, because headings and summaries now stand between the documents of one page.
8. `build_epub.py`.

Cost, helpers at the highest effort: about 36,000 tokens a page for the proofreading and the same for a blind reading. A second blind reading of the fifteen hardest pages found nothing to correct, so with readable pages the audit sample is enough. Read a page twice only where `check_docs.py` says that neither machine could read it AND the proofreader marked doubts.

A large volume: V.B.2 (two volumes, about 280 typed pages each, 173 documents, 153,000 words) went the same way in two hours each, no error in 9,144 audited words. The helper who proofreads a
stretch also goes through that stretch of the skeleton plan, since he has the pages in front of him; the pieces of the plan are joined. The house rules below then belong in his brief. When
volumes of one set are made side by side, settle the rules below in one shared note before the first page is typed: headings, opening lines, titles, what stays out.

## What the book looks like (keep it the same, so that the volumes sound alike)

- `##` the year, or the study's own division. `###` one document: "Document 12. Memorandum, Roosevelt to Hull, January 24, 1944": the study's number, then kind, from, to and date as the document's own page gives them. The study's list is sometimes wrong about who wrote to whom (three times in V.B.1): the page decides. `####` enclosures, annexes, covering notes. Never begin a heading with a bare "1.": the voice says "Part 1".
- In italics under it: "Summary: ..." = the study's own description from its list of documents, without the names and the date that the heading has. So the list is not read out as a list, and not lost.
- One opening line: the document's own heading in natural words: from, to, telegram number, place, date, time, classification (once, "Top secret."), subject. Where a later stamp says something else than the typed classification, the typed one counts. File numbers, stamps, copies-to lines, typists' initials, running heads, page headings of telegrams and catchwords stay out. A telegram's number at the start of its text ("1196. General de Gaulle asked me ...") moves into the heading.
- Signatures on a line of their own in ordinary letters, editors' brackets closed ("C[ordell] H[ull]" is Cordell Hull). Initials are resolved only from the page itself (the typist's line).
- Foot notes of printed pages: sources, page references and "not printed" stay out. A fact, an answer that was sent, an abbreviation, a code word, who a less known person was: `[Note: ...]` after the paragraph, led in by the word it hangs on if it needs it ("Sextant: code word for the Cairo Conference"). A note on the heading goes into the opening line. Notes with lists of their own: see `scripts/notes/join_notes.py`.
- Telegrams by the hundred (V.B.2): "### Document 68. Telegram 431, Marshall to the Embassy in Paris, February 3, 1947"; incoming "Telegram 595, Caffery in Paris to the Secretary of State, February 6, 1946"; to
  many posts "Circular telegram, Byrnes to diplomatic and consular officers, April 18, 1946". The sender is the name at the end of the telegram, whatever the study's list says. The number before the first word gets a
  tag of its own (`@num 595`) and goes into heading and opening line. Lines at the end that only say to whom it was sent, repeated or passed get `@route` and stay out. Telegraph English stays as typed (Dept,
  urtel, wld, QTE, UNQTE), the recording says it in full; what is in capitals only because of the typist becomes ordinary letters when the volume is joined.
- Drafts corrected by hand: the text as corrected, since that was sent. A struck-out sentence that can still be read: `[Struck out before sending: ...]` after its paragraph. Remarks by hand on memoranda: `[Written in by hand
  after "will not": "..."]`, `[Remark by hand at the foot of the page: "..."]`.
- Titles inside a long paper: `####` only for its main divisions, in sentence case; smaller ones a line of their own with a full stop. A table `[Table: ...]`, a map `[Map: ...]`, one paragraph of sentences each. A page missing
  from the scan, a jump in the copy, words the typist skipped: one bracketed line that says so.
- A faint carbon leaves a word or figure open: the State Department's printed edition (history.state.gov, Foreign Relations of the United States) has many of these papers. Use it only to settle what is doubtful or plainly
  wrong on the page, never as the source of the text, and say in the log where it was used. It settled 58,000 for "50,000" and "Cao Daists" for "Bao Daists".
- A row of asterisks: `[Omission.]`. `???` in a telegram: `[garbled]`. A gap in a typed copy: `[blank]`.
- The end or beginning of another paper on the same photographed page is kept as a short section of its own that says what it is.
- A sentence in a foreign language stays; its English follows in brackets if the volume itself has it.
- Names typed in capitals only to stand out (THE PRESIDENT, PRAVDA): ordinary letters. Indochina, Indo-China and Indo China as each document has them; the voice says all three alike.
