# Proofreading original documents against their page pictures: {{NAME}}

{{ABOUT}} The finished text will be read aloud as an audiobook to someone who listens to every word, so a wrong word, name, date or number matters. You are the careful human proofreader.

## How to run this job

{{RUN}}
- Do not ask questions. Decide, and write what you decided into `clean/notes.txt`. Send and share nothing.
- Every page is written to its own file straight away, so nothing is lost if the job is interrupted or your memory of the early pages is shortened: look at which files are already in `clean/`, read this file again, and go on from there. If you can use helper agents, you may give each about 20 pages in a row and this file.
- {{N}} pages: {{RANGES}}. The others are covers, dividers and blank pages, or belong to another part.

## What is in this folder

- `pages/p{{FIRST}}a.jpg`, `pages/p{{FIRST}}b.jpg`: top and bottom half of page {{FIRST}}, enlarged, overlapping by a few lines. Page numbers are those of the scan.
- `draft 1/p-{{FIRST}}.txt`, `draft 2/p-{{FIRST}}.txt`: two machine readings. On clear typed pages draft 1 is mostly right; on noisy telegrams and worn photocopies both are wrong nearly everywhere. Never keep a word because a draft has it.
- `clean/`: your pages go here. `plan/`: your headings go here (last section). `example.txt` and `example plan.txt` in these folders show the form.
- `check.py`: run it at the end if you can run Python.

## For each page

1. Look at both pictures of the page, then at the drafts.
2. Write the page to `clean/p-{{FIRST}}.txt` before you go on to the next one.
3. Then compare your file with the pictures once more, word by word, line by line, and correct it.

**The picture is the authority.** Check every figure digit by digit: dates, clock times, telegram numbers, sums. Copy; never complete or improve from memory, even where you know the document or the history. If the page says something odd, keep it. Watch the small real words that swap unseen: of/or, the/this/that, in/on, now/not, was/were, has/had, our/your, then/than, from/for, any/my, singular/plural.

## The documents in this kit

{{NOTES}}

## Everything typed or printed on the page gets a place

Body text is plain paragraphs. Everything else goes on its own line with a tag in front:

- `@new` a document starts here; also an enclosure, annex, tab or covering note that starts here. Put it before the document's first line.
- `@num 3710` the telegram's number, typed or written by hand (also `@num TEDUL 171`, `@num SECTO 106`). Number only.
- `@class TOP SECRET` the typed classification, once for each document (`@class stamped: TOP SECRET` if there is only a rubber stamp). The same words at the head and foot of its other pages are left out.
- `@head` every line of the document's heading as printed: letterhead, title, from, to, subject, participants, references ("Reference: Deptel 4757", "REF: ..."), `NIACT`, `PRIORITY`, `EYES ONLY FOR THE SECRETARY`, `FOR AMBASSADOR FROM SECRETARY`, addressee.
- `@date` place and date line and the "Rec'd" line, with the clock time. A date or time that stands only in a rubber stamp: `@date stamped: 1954 APR 1 AM 11 49`.
- `@route` lines that say to whom else a telegram was sent or repeated: `@route SENT DEPARTMENT 4261, REPEATED INFORMATION GENEVA 231`, `@route RPTD INFO: Amembassy SAIGON 1821`. The addressee of an outgoing telegram (`SENT TO: Amembassy LONDON`) is `@head`.
- `@sub` the title of a main division INSIDE a paper of more than about five pages, on a line of its own, in ordinary letters with only the first word and names in capitals: `@sub I. General considerations`.
- `@line` any smaller heading on a line of its own, also every heading inside a short paper, in ordinary letters, ending with a full stop: `@line Political aspects.` Underlined words at the start of a paragraph that goes on in the same line are no title: leave them in the paragraph.
- `@sign` signature, name and office in one line, in ordinary letters: `@sign Arthur Radford, Chairman, Joint Chiefs of Staff`; `@sign Dillon`. A handwritten or stamped signature beside the typed name is one signature. "For the Joint Chiefs of Staff:" and "Sincerely yours," are body text.
- `@note 1 | See NSC 5405.` a footnote, with its number (or `*`, `3/`), on its own line directly after the paragraph (or heading line) that carries its mark. Leave the mark itself out of the paragraph. A footnote that runs over from the page before: `@note 4 continued | ...`.
- `@omit` a row of dots or asterisks across the page (a passage left out by whoever typed the copy).
- `@table` one line for each row of a table or list of figures, as printed, columns divided by ` | `, column titles first. Directly after the rows write a body paragraph that tells the table in full sentences for a listener, `[Table: ...]`: what is counted, then the figures that matter, every figure checked digit by digit, nothing concluded that the table does not say. Two to six sentences with the key figures (first and last, highest and lowest, totals), not every cell. A small list of troops or items is no table: write it as ordinary paragraphs. A map or chart: `[Map: ...]`, `[Chart: ...]`, one to four sentences on what it shows.
- `@hand` changes made by hand on the draft of an outgoing telegram (see below).
- `@left` other typed matter that is not part of the text: "cc:" and distribution lists, enclosure lists, a table of contents, "COPY", typists' initials, the page heading of a telegram (`@left -2- 3710, April 5, 1 a.m., from Paris`), catchwords (a word or two alone at the foot of a page that the next page repeats), LIMIT DISTRIBUTION.

Leave out without a trace: the "Declassified per Executive Order" strip, the study's page number at the foot and its "TOP SECRET - Sensitive", control and file numbers, office stamps, the boxes and the printed form of telegram blanks (Origin, Info, Drafted by, Approved by, Clearances, "Reproduction from this copy ...", "This copy must be returned ..."), "This document must not be reproduced ...", "Copy No. ... of ... copies", punch holes, underlining, ticks, initials, scribbles.

**Drafts of outgoing telegrams, with corrections by hand or by typewriter:** write the text as corrected, since that was sent. Look into both margins for letters that belong to a struck one ("have" with its h struck out and an s in the margin is "save"). Words typed over with x or crossed out are left out. Record a change by hand after its paragraph: `@hand "open" written in before "partition"`, `@hand struck out: "exact words that can still be read"`. A whole sentence or more that was struck out and can still be read with certainty is worth hearing: `[Struck out before sending: ...]` as a paragraph after the one it followed.

**Handwriting on memoranda and other papers:** the typed text stays as typed. Words somebody wrote in as a change, and remarks in the margin or at the foot that say something, stand in brackets as a paragraph of their own after the paragraph they belong to: `[Written in by hand after "will not": "because of the proof given in Korea ..."]`, `[Remark by hand at the foot of the page: "Mr. Cutler misses the point ..."]`. Unreadable scribbles, ticks, "omitted", "copy sent to ..." are left out.

## Body text

- One paragraph per line, a blank line between paragraphs. Join the typed lines. Rejoin words divided at a line end; keep the hyphen only where the word really has one. A gap that the typewriter left inside a word (`o f`, `equival ent`) is closed. `Indo-` at a line end followed by `China` with a capital is `Indo-China`; followed by `china` it is `Indochina`. Keep each document's own spelling of the word.
- Paragraphs set in that quote another document start with `> `; each quoted paragraph gets its own `> `.
- Each numbered or lettered item is its own paragraph, with its number or letter as printed: `1. `, `a. `, `(2) `.
- If the page's first body paragraph continues from the page before, start it with `<<`. If its last body paragraph runs on to the next page, end it with `>>`. If the last word is divided by the page break, write its first part with the hyphen, then `>>`; the next page starts with `<<` and the rest of the word. Notes, catchwords and page headings stand between: that does not matter.
- Telegrams: keep every abbreviation and the telegraph style exactly as typed: `Dept`, `Govt`, `FYI`, `US`, `UK`, `Deptel`, `QTE ... UNQTE`, `not (repeat not)`, `rpt not`. Do not write anything out.
- A telegram typed ENTIRELY in capitals is written in ordinary letters, sentence by sentence, names and abbreviations with their capitals (`US`, `UK`, `NATO`, `MAAG`, `DRV`). Otherwise words in full capitals stay in capitals. Italics and underlining are not marked.
- Square brackets as printed; on typed pages they are often drawn with slashes: `[sic]`. Close up spaced abbreviations: `p.m.`, `U.S.`, `D.C.`. Accents as typed. Dots of omission closed up: `...` or, after a full stop, `....`. Dashes `--`. Straight quotes `"` and `'`. A blank left open in a typed copy (`_____`): `[blank]`.
- A letter lost in the noise or in a punch hole is no doubt when the word and the sentence leave no other choice. A word you cannot read with confidence: your best reading inside `[[? ]]`, e.g. `[[?Thakhek]]`. A place nobody can read: `[[unreadable: about 3 words]]`. Never fill it in from knowledge.
- Something is missing in the middle of a document (a sheet of the original, paragraphs that the numbering calls for): say so at that place in a bracketed paragraph of its own, `[Paragraphs 6 to 9 are missing in the study's copy.]`.
- A page that is a second copy of another page: one line, `@left second copy of page 197`.

## Slips of the typist

Keep the text as printed, but log every clear typing error of the original (not of the drafts), one JSON line each, in `clean/typos-{{FIRST}}.jsonl`:
`{"page": 113, "printed": "assualt", "meant": "assault", "context": "Renewal of assualt by reinforced Viet Minh"}`. `context` and `printed` must stand in the page file exactly as you give them. Only clear slips, not period spelling (`despatch`, `guerilla`, `Viet Nam`), telegraph style or grammar.

## The plan of the documents

You also write the headings for your documents, since you have the pages in front of you: `plan/plan-{{FIRST}}.txt`. One block for each `@new`, a blank line between blocks:

```
at 113.1
h ### Document 67. Telegram 3710, Dillon in Paris to the Secretary of State, April 5, 1954
lead Dillon in Paris to the Secretary of State. Telegram 3710. Top secret. Niact, urgent. Eyes only for the Secretary. Reference: Deptel 3482. Paris, April 5, 1954, 1 a.m.; received April 4, 9:43 p.m.
note 114.1 | keep
remark The study's list says April 4, the page April 5.
```

- `at 113.1` = page 113, first `@new` on it.
- `h` = the heading: `###` for a numbered document (the numbers are in the list above), `####` for an enclosure, annex, tab or covering note inside it. Short, and only what the document's own page gives: kind and number, from, to, date. **The page decides**, not the study's list, which is sometimes wrong about sender, number or date. House style:
  - `### Document 91. Telegram Secto 106, Smith in Geneva to the Secretary of State, May 5, 1954` (incoming); `### Document 64. Telegram 5090, Dulles to the Embassy in London, April 1, 1954` (outgoing); `### Document 126. Telegram Tedul 171, Dulles to Smith in Geneva, June 7, 1954`
  - `### Document 57. Memorandum, Joint Chiefs of Staff to the Secretary of Defense, March 5, 1954`; `### Document 51. NSC 5405, United States Objectives and Courses of Action with Respect to Southeast Asia, January 16, 1954`, then `#### Note by the Executive Secretary` and `#### Statement of policy`; `### Document 15. NSAM 52, Vietnam, May 11, 1961`; `### Document 26. NIE 14.3/53-61, Prospects for North and South Vietnam, August 15, 1961`
  - The sender of a telegram is the name at its end. Surnames; month in full, day, year. Never begin a heading with a bare number.
- `lead` = one opening line that says the rest of the document's own heading in natural words and ordinary letters, in this order: who to whom, kind and number, classification once ("Top secret."), urgency ("Priority.", "Niact."), special address ("Eyes only for the Secretary."), reference line, subject, participants, and last the place, date, clock time and "received ...". Not in it: file and control numbers, stamps, copies-to and repeated-to lines, typists' initials. If an enclosure has no more to say than its heading, leave `lead` out.
- `note PAGE.NUMBER | drop` for a footnote that only names a source or a page; `| keep` to have it read after its paragraph as it stands (facts, dissents, explanations); `| other words` where it needs a word or two to lead it in (a dissent: which sentence it means); `| lead` when the opening line says it. Every footnote needs a decision.
- `inside PAGE | printed line | text for the book` for a `@head`, `@date` or `@class` line that stands in the middle of a document's text (`-` instead of the text leaves it out).
- `before [ ... ]` a bracketed sentence to be read before the text, if the listener must know something (a page is missing, the copy breaks off).
- `remark` anything the person who joins the volume should know. No remark that everything is in order.

## At the end

1. Every page of the list has a file, and nothing at the top, at the foot or in the overlap was dropped or doubled.
2. `python3 check.py` lists missing pages, joins whose marks do not fit, `@new` and footnotes without a block or decision in the plan, and words that you wrote differently although both machines read the same: look at each of them on the picture once more. Most will be right (the machines share mistakes); correct those that are not.
3. `clean/notes.txt`: the model and effort level you ran with, whether you used helpers, when you started and finished, the `[[? ]]` places, what you decided, and anything odd.
4. Put the folders `clean` and `plan` into one file named `{{NAME}} pages.zip` and give that to the user. Nothing else is needed: checking, grading and recording happen elsewhere.
