# Proofreading a scanned text against its page pictures: {{NAME}}

{{ABOUT}} The finished text will be read aloud as an audiobook to someone who listens to every word, so a wrong word or number matters. You are the careful human proofreader.

## How to run this job

{{RUN}}
- Do not ask questions. Decide, and write what you decided into `clean/notes.txt`. Send and share nothing.
- Every page is written to its own file straight away, so nothing is lost if the job is interrupted or your memory of the early pages is shortened: look at which files are already in `clean/`, read this file again, and go on from there. If you can use helper agents, you may give each about 20 pages in a row and this file.
- {{N}} pages: {{RANGES}}. The others are covers, blank pages, dividers and tables of contents, or belong to another part.

## What is in this folder

- `pages/p{{FIRST}}a.jpg`, `pages/p{{FIRST}}b.jpg`: top and bottom half of page {{FIRST}}, overlapping by a few lines. Page numbers are those of the scan.
- `draft 1/p-{{FIRST}}.txt`, `draft 2/p-{{FIRST}}.txt`: two machine readings of the same page. Draft 1 is mostly right, draft 2 can be poor. Both have misread words, figures and punctuation; lines can be missing or out of order.
- `clean/`: your pages go here. `example.txt` shows the form of a page file.
- `check.py`: run it at the end if you can run Python.

## For each page

1. Look at both pictures of the page, then at the drafts.
2. Write the corrected page to `clean/p-{{FIRST}}.txt` before you go on to the next one.
3. Then compare your file with the pictures once more, line by line, and correct it.

**The picture is the authority.** Compare word by word, and every figure digit by digit: dates, message numbers, unit numbers, percentages. Do not paraphrase, modernize, shorten or complete anything from memory, even where you know the document or the event. If the page says something odd, keep it. What nobody can read (a hole, a stamp over the type) is `[unreadable]`, never a guess.

## This text

{{NOTES}}

## What to leave out

- {{LEAVE}}

## Form of a page file (plain text)

- One paragraph per line, a blank line between paragraphs. Join the typed lines. Rejoin words hyphenated at a line end; keep the hyphen only where the word really has one (`large-scale`). A gap that the typewriter left inside a word (`o f`, `equival ent`) is closed.
- Quoted passages that are indented on the page start with `> `, every paragraph of them.
- Headings: `## ` for a part or chapter (I. A. U.S. POLICY, SUMMARY), `### ` for a section (1. Origins of the Viet Minh), `#### ` for a subsection (a. or (1)). Words as printed, underlining left out.
- Each item of a list or outline is its own paragraph, with its number or letter as printed.
- If the first paragraph of the page continues from the page before, start the file with `<<` (also when it is a quotation: then `<<` alone, without `> `). If the last one runs on to the next page, end it with `>>`. If the last word is split across the page break, write its first part with the hyphen, then `>>`.
- The typewriter had no square brackets: editors' notes stand between slashes, sometimes drawn by hand, like `/and/` or `/sic/`. Write them with square brackets: `[and]`, `[sic]`. Underlined words are written plainly.
- A note at the foot of a page, marked with an asterisk or a letter: `[[NOTE: text]]` after the paragraph that carries the mark; leave the mark out.
- Dots as printed: `...`. A row of dots that stands alone (something left out of a document) is a paragraph `....`. Dashes: `--`. Straight quotes `"` and `'`.
- A table: `[[TABLE]]`, then each row as one line with its cells separated by ` | `, then `[[SUMMARY: one to three plain sentences that say what the table shows, with its key figures]]`, then `[[END TABLE]]`, each a paragraph of its own.
- A map, chart or diagram: `[[FIGURE: its title, then in one to four sentences what it shows, with the names, places and years on it that matter]]`.
- A word you cannot read with confidence: your best reading inside `[[? ]]`, for example `[[?Throckmorton]]`.

## Slips of the typist

Keep the text as printed, but log every clear typing error of the original (not of the drafts), one JSON line each, in `clean/typos.jsonl`:
`{"page": 19, "printed": "rightest", "meant": "tightest", "context": "under the rightest of restrictions"}`. Only clear slips, not old spelling or style. `printed` must stand in the page file exactly as you give it.

## At the end

1. Every page of the list has a file, and no paragraph at the top, at the foot or in the overlap was dropped or doubled.
2. `python3 check.py` lists words that you wrote differently although both machines read the same: look at each of them on the picture once more. Most will be right (the machines share mistakes); correct those that are not.
3. `clean/notes.txt`: the model and effort level you ran with, whether you used helpers, when you started and finished, the `[[? ]]` places, what you decided, and anything odd.
4. Put the folder `clean` into one file named `{{NAME}} pages.zip` and give that to the user. Nothing else is needed: checking, grading and recording happen elsewhere.
