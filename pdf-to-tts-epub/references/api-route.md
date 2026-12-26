# Proofreading through the API

The same careful look at every page, done by scripts with an API key instead of by an agent. It suits a user with API credit to spend, a long book or many books. For
a user without a key: helpers (`proofread-route.md`) or kits (`kits.md`).

**Measured on 24 December 2026** with 15 volumes of the Pentagon Papers (2,745 pages: studies with footnotes and chronologies, and four volumes of original documents, many
of them worn photocopies): 0 wrong words in 75,604 on 228 blind pages, grade A for each of them. $183.29 in all, 6 to 7 cents a page with every step. From the first
batch to the last 47 minutes; a batch came back in one to three. (Kits for another agent cost 30 to 36 cents a page, helpers about 25,000 tokens.)

Nobody checks the proofreader in between, so every page is read **twice, by two readers who know nothing of each other**: one corrects the machine reading from two half-page
pictures, the other writes the page out from one large picture without any draft. A script compares them word by word. Every place where they differ, and every place where
both machine readings agree against both readers, goes back to the model with an enlarged picture, for that place alone.

## Who sends

The API refuses keys of another organization that come out of a cloud sandbox (403, "Access restricted by network policy", since December 2026). Do not look for a way around it: the user's own
computer sends, with a small program that he starts himself.

- Copy `scripts/api/runner.command` into a folder on his computer (for example `API run/Start.command`), set LIMIT (dollars) in it, and let him double-click it. It sends what lies in
  `to send/`, fetches the answers into `answers/`, stops at the limit, keeps a log in `state/log.txt` that you can read yourself, and ends when it finds a file `to send/finished`.
- On your side set `API_FOLDER` to that folder: `api.py` then writes requests there instead of sending them, and `get` reads the answers from there.
- **The key** goes from the user into a text file beside the folder, never into the chat. Never print it. Ask for the limits first (what is left of the credit, whether auto-reload is off), set LIMIT below that,
  empty the file at the end and tell him that the key can be revoked. To go past a limit that you promised, ask.
- With a key of your own organization everything can run in one place: `ANTHROPIC_KEY_FILE`, `API_CAP`, no `API_FOLDER`.

## The pages

```
python3 scripts/prep_pages.py doc.pdf VOL/ws                     # as always
python3 scripts/api/turn.py doc.pdf VOL/ws 33 84 85              # pages that lie on their side: turned, prepared again
VOL/api/notes.md      first line the title, then what is special in this text (as in a kit)
VOL/api/pages.txt     the pages, "5-11,13,15-149": everything but covers, bare title pages and dividers (look at them on a contact sheet)
VOL/api/documents     an empty file, for a volume of original documents (other rules, RULES-documents.md)

P="python3 scripts/api/proof_api.py"                             # run from the folder that holds the volumes; batches.json and cost.json lie there
$P pics VOL --pdf doc.pdf                                        # pictures for the second reading and the decisions
$P a VOL; $P b VOL; $P get VOL                                   # the two readings                              2.5 and 2.1 cents a page
$P compare VOL; $P c VOL; $P get VOL; $P apply VOL               # a decision for each differing place           2.1 cents for one page in three
$P d VOL --n 14; $P get VOL --which d                            # blind check                                   3.4 cents a page
```

The finished pages are in `VOL/api/clean/`, with the typists' slips and the notes. **Compare the list of files with `pages.txt`.** One page of 2,745 came back empty in both readings ("Output blocked by
content filtering policy", a public document); the book would have said that the page was missing in the original. Read such a page yourself from its picture and say so in the record.

## The text

What needs no picture costs little (5 percent of the whole) and catches what two readers of single pages cannot see. The scripts are in `scripts/api/join/`; run them in a working folder of the book with
`PROOF_VOLS` set to the folder that holds the volumes, and with your own `cfg.py` and `titles.py` there (studies) or `books.py` and `decide.py` (documents). The four examples are the real files of the 15 volumes.

**Studies with footnotes and chronologies**

1. `text_req.py VOL ...` writes three batches: *notes* (which footnotes say something worth hearing, in their own words; 45 of 1,580 did), *caps* (telegrams typed in capitals, in ordinary letters; check that every
   word is the same), *read* (the whole text once through for sense). `take.py` puts the answers into `notes_decided.json`, `caps.json` and `reads.json`; `chknotes.py VOL` checks that the chosen notes are the notes' own words, in their order; `mkdoubts.answers()` takes the third.
2. `mkdoubts.make(VOL, [...])` writes `VOL/api/doubts.json`; `$P e VOL --pdf doc.pdf` sends every marked place with the enlarged picture (2.2 cents a page). **Never change a word from the remark alone**: of 668
   places marked in 15 volumes 204 were changed, nearly all typists' slips or form, a handful real misreadings; in the others the page says exactly what looked odd. `strips.py OUT VOL:PAGE.N ...` puts the lines round marked places on one sheet, to look at them yourself; `efix.py VOL` lists the answers; your own decision goes into `cfg.py`, `own`.
3. `marks.py`: do the footnote marks and the lists fit, chapter by chapter? In one volume two lists had no heading on the page; they stood in the text as paragraphs, and notes were read at the wrong marks.
4. `fin.py VOL` joins; `cfg.py` holds what is special (pages left out, titles, levels, `post` for single places). `jc.py` compares every word of the pages with the book, `slipleft.py` shows slips that were not placed.
5. `final.py` adds title, introduction and the sentence over the chronology.

**Original documents** (rules and book plan: `documents.md`)

1. `vdocs.py VOL` reads the volume's own list of documents; `plan_req.py` asks for each document: heading, opening line, foot notes, lines inside the text, slips in the summary. `read_req.py` is the read-through.
2. Step e as above. `mkbook.py VOL` builds the book from the pages, the plan and `decide.py`, and prints under TO SETTLE what still needs a decision. Read all headings and opening lines yourself: they are the only words in the book that are not the page's.
3. `jcdoc.py VOL`: every paragraph of the pages is in the book.

Then the usual gates (`proofread.py`, `spell.py`, `stray.py`), `say.py` over every paragraph, `grade.py` against the blind pages, build, file. Grade the version that is being replaced on the same pages.

## What to know

- **Price** (Opus 5.6, December 2026): $4 and $20 per million tokens in and out, half in a batch. A half-page picture is about 1,300 tokens, a large one at most 4,784. Pictures larger than 2,576 pixels on the
  long edge or 4,784 patches of 28 x 28 are shrunk by the service, so make them no larger. Look the prices up again.
- **Model and effort** are fixed in the script (`api.py`, MODEL; `--effort high`), and every answer is checked to come from that model.
- One batch may hold 256 MB; `api.py` cuts longer ones at 100 MB (`#1`, `#2`). Answers stay for 29 days. A request that failed is not paid for; running the step again with a new `--tag` sends only what is missing.
- Figures (maps, charts) are described, not transcribed, so the comparison leaves them out: look at each one.
- Never let the script fill in what neither reader could read. `[unreadable]` and `[[?word]]` are settled by looking (`crop_lines.py`), or the book says that it cannot be read.
- Try one short volume with known text first when the material is new.
