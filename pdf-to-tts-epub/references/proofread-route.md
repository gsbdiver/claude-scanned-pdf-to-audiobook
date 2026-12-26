# The proofread route: every page checked against its picture

This is the standard for anything a person will listen to from start to finish. It replaced the 3.x pipeline as the default
because the 3.x result, graded "A" by its own spelling gate, still carried about one wrong word in every 1,200, and a book made
with the first version carried one in 75, including dropped years and troop figures that no gate could see.

The idea: two machines read the page, a careful reader checks the result against the picture of the page, a script looks for
anything the reader could have made up, and a different reader who has seen none of it grades the finished book.

## Cost, and asking first

Proofreading by helper agents used about 23,000 tokens a page (191 pages: 4.3 million; the blind audit of 24 pages: 0.4 million).
Say that before starting, and use helpers only when the user has agreed. Without helpers, read the page images yourself in
batches; for a short document that is the better choice anyway. If the user wants a quick or bulk conversion, use
`fast-route.md` and say what grade to expect.

## 1. Prepare the pages

```
python3 scripts/prep_pages.py doc.pdf WS --budget 160        # run again until "0 left"
```

Read a few drafts beside their pictures before you go on. Paper that is brown or shadowed is evened out by itself. If a draft is still full of debris, the page lies on its side (`scripts/api/turn.py` turns the
picture) or has several columns: cut it into its columns first.

Look at the contents page and a few others, then write down which pages are body text (printed page numbers should run without a
gap), which are endnotes, dividers or blanks, and the document's own list of chapters and sections.

## 2. Proofread

Copy `references/proofreader-brief.md` to `WS/PROOF.md`, fill in the workspace path and anything special about this document
(its markings to leave out, its way of typing brackets, its odd terms). Split the body into runs of about 20 pages and give each
run to one helper with "read WS/PROOF.md and follow it for pages N to M". Each writes `WS/clean/p-NNN.txt` page by page, so a
stopped helper loses nothing, and logs clear typing errors in the original to `WS/clean/typos-N.jsonl`.

What makes it work: the picture is the authority, the machine draft is only a starting point, one file per page is written
straight away, nothing is completed from memory (famous speeches and memos are the trap), and doubtful words are marked
`[[? ]]` instead of guessed.

## 3. Check the proofreaders

```
python3 scripts/check_pages.py WS --pages 7-86,97-143
```

It lists missing pages, unread words, page joins that do not match, and every word the proofreader changed although both machines
had read it the same way. The last list is short (94 places in 75,000 words) and is the only place an invention could hide.
It also lists every figure that neither
machine read on that page (5 of 1,346 in IV.C.7.b, all right). Settle each on the image: `python3 scripts/crop_lines.py WS out.jpg 48:"evidence of" 60:"interpreted as a"`.

Three more checks that cost machine time only, for a book that must be right:
- `onesided.py WS PAGES` lists places where only one of the two machines has another real word (of/or, on/in). 680 places in 136 pages, read down
  once. `check_pages.py` cannot show these.
- `stars.py WS PAGES` counts rows of asterisks (words left out of a quotation) on the pictures; no machine reads them.
- After joining, `documents/pages_in_book.py WS/clean KEYS` and `documents/grade_docs.py book.md KEYS --slips slips.txt --notes` compare every page, not a sample, with
  the finished book in seconds; `documents/punctuation.py book.md KEYS` does the same for the punctuation. What they list must be a corrected slip or done on
  purpose. `coverage.py` only finds lost pages; run it on a proofread text with `--least .80`, since a lost page whose words stand elsewhere too passes the usual limit.

A second full reading by other helpers is not worth its price on clear pages: twice (154 and 69 pages) it found one wrong word in all.

## 4. Join

```
python3 scripts/join_pages.py WS book.md --body 7-86,97-143,149-212 --title "..." --intro "..." --fixes fixes.json --log slips.txt
```

Clear typing errors of the original are read as plainly meant ("sin the war" as "win the war", "Option F" as "Option B" when the
list runs A, B, C). Judge the ones that change the meaning yourself, keep a slip as printed when the printed word also makes
sense, and keep `slips.txt` with the book so every change can be traced. Cables typed in capitals read better in ordinary case;
convert them in a small script that asserts the letters are unchanged (`new.upper() == old.upper()`). Drop routing codes and the
paragraph marks (U), (S), (TS), (C).

`python3 scripts/arrived.py book.md WS/clean` then looks for what the join itself can lose: SLIP, a logged correction that never reached the book (40 of 4,009 in 49 volumes); TABLE, rows of a table without a
"[Table: ...]" beside them, which leaves the table out without a word (twice in 49 volumes, and no other check, audit or listener saw it); NOTE, a note between a colon and its quotation. LOST lists slips whose sentence is in the book in
neither form: foot notes left out on purpose, or a missing paragraph.

Then run the gates of stages 7 and 9 in `fast-route.md` (`spell.py`: every unknown word should now be a real name or term; `proofread.py`;
`stray.py`) and check the headings against the document's own contents page.

## Footnotes

A footnote that only names a source is left out. Where footnotes say things worth hearing, the proofreader leaves `{{18}}` at the mark and writes
the note once at the foot of the page file (format at the top of `scripts/notes/join_notes.py`, which takes the place of `join_pages.py`): the
note then stands behind the paragraph that carries its mark, over any number of pages. `notes_check.py WS` finds marks without notes,
`grade_notes.py` compares text and notes separately. `plain_caps.py` puts names typed in capitals only to stand out (PRESIDENT JOHNSON)
into ordinary letters and stops if anything but case would change.

## 5. Grade it

See `references/measured-grade.md`. Do this before replacing anything, and give the old version the same test so the user can see
what the work bought.

## Repairing a book that was not proofread

`scripts/disagree.py` compares an existing text with both machine readings and lists only the plausible errors; with
`stray.py` and `crop_lines.py` it brings a decent conversion close to the proofread standard for almost no cost. It cannot find an
error that both machines and the book share, so grade the result as well.
