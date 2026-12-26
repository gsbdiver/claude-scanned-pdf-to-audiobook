# Proofreading by an agent somewhere else: kits

Proofreading the pictures is the expensive part of a book, and it needs nothing from this workspace except the pictures and a draft. So it
can be handed to another agent, on another computer or another budget (a second assistant with its own credit, a colleague's account), while
preparing, checking, grading, joining and recording stay here. The user carries the zips over and brings the results back.

Measured on 24 December 2026 with Pentagon Papers IV.C.4: 41 pages in one session of 11 minutes by another agent (Opus 5.6), 0 differences in a blind
check of 14 pages and 4,568 words, grade A. The night after, 731 pages of five volumes in 13 kits: 0 differences in 24,498 words on 63 blind pages. 10 to 15
minutes a kit, five to eight at a time, about 30 cents a page (55 for the first).

## Make the kits

```
python3 scripts/prep_pages.py doc.pdf WS                 # as always
python3 scripts/kit/mkkit.py kits.json OUT_DIR           # format at the top of the script
```

- One kit is one job for one session: 40 to 70 pages, cut where a chapter or section ends. About 0.4 MB a page; keep a zip under 30 MB
  and ask what one message can carry (ours took 64 MB in all, so two or three zips a message, and worked on five at a time).
- Leave out covers, blank pages and dividers. **A contents page can carry the beginning of the text below its table**: two did, their first paragraphs were missing from the kits,
  and the book would have begun in mid-sentence. Look at every page that is left out (a contact sheet), or simply send the contents pages too.
- Pictures at JPEG quality 60 read as well as at 85 and take 60 percent of the room: three kits of 65 pages in one message of 64 MB.
- Two papers printed side by side: say in the notes that they are written passage by passage in turn, or the proofreader reads across the columns.
- Say in `notes` what is special in this text and look at a dozen of its pages first:
  which titles are `##`, `###`, `####`; how cable heads, signatures, lists of people, interviews, footnote marks, two columns, tables and charts are to
  be written. Every tag you invent must be resolved when the pages are joined.
- `run` holds the rules for the run: do it all yourself in this task, start no other kind of session, which model from the first page to the last
  ("if the task ever runs on another model, stop and say so": the first test began on a smaller model than asked for), ask no questions,
  note what was decided, send and share nothing.
- Try one kit on a short volume before sending the rest.
- `blind` makes one more kit, for the grade: pages drawn at random, pictures only. Give it to a session of its own that sees neither the drafts nor
  the proofread pages. One such kit can hold the samples of several books.

## Text for the user to paste

Short, one message for any number of zips: "Each attached zip is its own job. Start a separate task for each, on MODEL. In each task unpack the zip and follow its
START HERE.md to the end. Don't ask me questions: decide, and note what you decided. Give me each finished zip as soon as it is done."

Tell the user what it will cost and where the meter is before all of them go out, and which order matters if the budget may not reach.

## When the pages come back

1. Read `notes.txt` (model, second reading, what was decided) and count the files.
2. Copy the pages to `WS/clean` and run `check_pages.py WS --pages ...`: every word that differs from both machines is looked at on the picture. In the
   two kits so far each of them was right.
3. The slips in `typos.jsonl` are corrected at the join and logged, the odd places in the notes are read on the picture.
4. Join with `scripts/kit/join/`: `kitjoin.py` (pages into paragraphs, words cut by a page break, slips corrected), `asm.py` (headings, notes moved behind their paragraph,
   signatures, capitals into ordinary letters), then `joincheck.py`, which compares every word of the pages with the book and prints what is missing or double. Each volume needs a
   small script of its own on top (`example IV.A.2.py`).
5. A slip that comes back on other pages is logged only once: search each logged slip through the whole volume. Where the same document is quoted twice in a volume, compare the two
   copies by machine; a real word that differs is a misreading or a slip.
6. A telegram in capitals with STOP: a rule that ends the sentence there must leave "put a stop to" and "order to stop" alone. A chart in the middle of a paragraph goes behind the paragraph.
7. The keys in `typos.jsonl` differ from task to task ("right", "meant", "correct"); `kitjoin.py` takes any of them.
8. Look at the first and last words of every paragraph of the joined book once: what begins small or ends without a mark was joined wrongly.
9. Gates, grade against the blind pages, build, record: as in `proofread-route.md` from stage 3 on.
