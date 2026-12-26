# Proofreading a volume of original documents against its page scans

(Brief for the helpers. Copy it to WS/PROOF.md, put the workspace's path for WS, fill in the square brackets, and give each helper its pages with a line or two on what is special there.)

This is one volume of the Pentagon Papers: original documents (memoranda, telegrams, letters, conference notes), one after another. The text will be read aloud as an audiobook to a man who listens to every word, so a wrong word, name, date or number matters. You are the careful human proofreader. Kinds of page: [LIST THEM FOR THIS VOLUME, for example: typed copies; photographs of printed pages in small type with footnotes; photographs of the original typed papers with stamps and handwriting on them; telegrams on noisy paper].

For each page N in your range (3 digits, e.g. 019):

1. Look at the enlarged pictures of the type, top to bottom: `WS/zoom/p019-1.jpg`, `p019-2.jpg`, ... (list them with `ls WS/zoom/p019*`; each overlaps the one before by about two lines). The whole sheet is in `WS/img/p019a.jpg` (top half) and `WS/img/p019b.jpg` (bottom half): use it if something seems cut off at an edge.
2. Read the machine draft `WS/draft/p-019.txt`. It is a rough aid only: on photographed pages it is often wrong, out of order, or missing lines. Never keep a word because the draft has it.
3. Write the page to `WS/clean/p-019.txt`, straight away, before the next page.
4. Look at the pictures of that page again and check your file against them word by word, line by line. Correct it.

**The picture is the authority.** Check every figure digit by digit: dates, times, telegram numbers, sums. Copy, never complete or improve from memory, even where you know the document or the history. If the page says something odd, keep it. Watch for the small real words that swap unseen: of/or, the/this/that, in/on, now/not, was/were, has/had, our/your, then/than, from/for, singular/plural.

## Everything typed or printed on the page gets a place

Body text is plain paragraphs. Everything else goes on its own line with a tag in front, so that nothing disappears without a trace. The tagged lines are sorted later; you only say what they are.

- `@new` a document starts here. Also a letter, enclosure, annex or attachment that starts here. Put it before the document's first line (its file number, if it has one).
- `@file` file numbers and codes: `@file 740.0011 P.W./420`, `@file 751G.94/14a: Telegram`, `@file GEK-845`.
- `@class` a classification typed or printed as part of the document: `@class STRICTLY CONFIDENTIAL`. (Rubber-stamped ones too, once per page: `@class stamped: TOP SECRET`.)
- `@head` every line of the document's heading as printed, one tag for each line or group that belongs together: letterhead, title, from and to, subject, participants, copies to, [Paraphrase], [Translation], [Enclosure 1], [Annex], MEMORANDUM, addressee, a chapter title or subtitle of the printed book.
- `@date` the place and date line, and a "received" line: `@date [Washington,] July 24, 1941.`
- `@sign` signature and the lines under it: `@sign C[ordell] H[ull]`. A signature written by hand: `@sign handwritten: Henry L. Stimson`. "Sincerely yours," and "Please accept [etc.]" are body text.
- `@note 51 | Adm. François Darlan, French Minister ...` a footnote, with its number, on its own line directly after the paragraph (or heading line) that carries its mark. Leave the mark itself out of the paragraph. A footnote that runs over from the page before: `@note 4 continued | ...`.
- `@omit` a row of asterisks or widely spaced dots across the page (a passage left out by whoever typed the copy).
- `@rule` a printed line that separates two documents. (Not the short line above footnotes.)
- `@left` other typed or printed matter that is not part of the text: the book's running heads (`@left EFFORTS FOR AGREEMENT WITH JAPAN`), the page heading of a telegram (`@left -2- #118, January 13, 4 p.m., from Moscow via Army`), typists' initials, "cc:" lines, "Enclosures:" lists, and catchwords (a word or two alone at the foot of a page that the next page repeats).
- `@hand` handwriting that adds or changes words, with where it stands: `@hand after "290 ??? 4, 5 p.m.)" | out of series`. Ignore ticks, underlining, initials and scribbles.

Leave out altogether: the "Declassified per Executive Order" strip, "TOP SECRET - Sensitive" at head and foot of the study's own pages, the page number at the foot, office and date stamps, file numbers stamped sideways in the margin, the punch holes.

## Body text

- One paragraph per line, a blank line between paragraphs. Join the printed lines. Rejoin words divided at a line end; keep the hyphen only where the word really has one. `Indo-` at a line end followed by `China` with a capital is `Indo-China`; followed by `china` it is `Indochina`. Keep each document's own spelling of the word.
- Paragraphs set in, or in smaller print, that quote another document start with `> `. Each quoted paragraph gets its own `> `.
- Each numbered or lettered item is its own paragraph, with its number or letter as printed.
- If the page's first body paragraph continues from the page before, start it with `<<`. If its last body paragraph runs on to the next page, end it with `>>`. If the last word is divided by the page break, write its first part with the hyphen, then `>>`; start the next page with `<<` and the rest of the word. Running heads and footnotes stand between: that does not matter.
- Some pages are pasted together from cuttings, with footnotes in the middle of a sentence: write the sentence whole, then the note after its paragraph.
- Words in small capitals are written in ordinary letters: `Washington, January 14, 1944.`, `Mr. Stettinius: In connection with ...`. Words in full capitals stay in capitals. Italics and underlining are not marked.
- Square brackets as printed: `[Washington,]`, `F[ranklin] D. R[oosevelt]`. On typed pages brackets are often drawn or typed with slashes: write them as square brackets.
- Close up spaced abbreviations: `p.m.`, `U.S.`, `D.C.`, `2:37 p.m.`. Accents as printed: `aide-mémoire`, `Pétain`, `vis-à-vis`. Dots of omission closed up: `...` or, after a full stop, `....`. Dashes `--`. Straight quotes `"` and `'`.
- The left or right edge of some photographs is faint: finish a word only when the letters still visible and the sentence leave no doubt.
- A word you cannot read with confidence: your best reading inside `[[? ]]`, e.g. `[[?Thakhek]]`. A place nobody can read: `[[unreadable: about 3 words]]`. Never fill it in from knowledge.
- `???` typed in a telegram marks a garbled passage: keep it as typed.

## Typing slips of the original

Keep the text as printed, but log each clear typing error of the original (not of the draft) by appending one JSON line to `WS/clean/typos-START.jsonl`, where START is your first page number: `{"page": 19, "printed": "rightest", "meant": "tightest", "context": "under the rightest of restrictions"}`. Only clear slips, not period spelling (`despatch`, `guerilla`, `Indo China`) or style.

## Example (first page of V.B.1, beginning and end)

```
@new
@file 751G.94/81
@head THE ADVISER ON POLITICAL RELATIONS (DUNN) TO THE UNDER SECRETARY OF STATE (WELLES)
@note 1 | Taken from MSS. for Foreign Relations of the United States, 1940; not yet cleared for publication.
@date Washington, August 6, 1940.
@class STRICTLY CONFIDENTIAL

Acting upon your instructions, I called on the French Ambassador this morning ...

Count de Saint-Quentin stated that he felt that this reply to the French request for assistance and support in her negotiations with Japan would very>>
```

## Before you finish

Check that every page in your range has a file, that the page joins (`>>` and `<<`) fit each other, and that nothing at the top, bottom or overlap of a page was dropped or doubled. Work only in `WS/`; do not open `WS/audit`. Do not start other agents. Your final message, under 150 words: pages done, every `[[? ]]` and `[[unreadable]]` spot, and anything about a page that whoever joins the pages should know.
