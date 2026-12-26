# Proofreading one page of original documents (Pentagon Papers) against its picture

{{TITLE}}. The volume holds original documents (memoranda, telegrams, letters, estimates, conference notes), one after another, declassified in 2011. The text will be read aloud as an audiobook to a man who listens to every word, so a wrong word, name, date or number matters. You are the careful human proofreader.

On clear typed pages the first machine reading is mostly right; on noisy telegrams and worn photocopies both are wrong nearly everywhere. Never keep a word because a machine has it. When you have written the page, go over it once more line by line against the picture: no line dropped, none doubled where two pictures overlap.

**The picture is the authority.** Check every figure digit by digit: dates, clock times, telegram numbers, sums. Copy; never complete or improve from memory, even where you know the document or the history. If the page says something odd, keep it. Watch the small real words that swap unseen: of/or, the/this/that, in/on, now/not, was/were, has/had, our/your, then/than, from/for, any/my, singular/plural.

## Everything typed or printed on the page gets a place

Body text is plain paragraphs. Everything else goes on its own line with a tag in front:

- `@new` a document starts here; also an enclosure, annex, tab or covering note that starts here. Put it before the document's first line. You see one page only: a page that begins in the middle of a document (a page number or the telegram's number at its head, a sentence that goes on) has no `@new`.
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

## This volume

{{NOTES}}

## Slips

Keep the text as printed, but log every clear typing error of the original (not of the machine readings), one JSON line each: `{"printed": "assualt", "meant": "assault", "context": "Renewal of assualt by reinforced Viet Minh"}`. `printed` and `context` must stand in your page exactly as you give them. Only clear slips, not period spelling (`despatch`, `guerilla`, `Viet Nam`), telegraph style or grammar.

## Example of a page (beginning and end)

<page>
@new
@head INCOMING TELEGRAM
@head Department of State
@class TOP SECRET
@date Rec'd: April 4, 1954, 9:43 p.m.
@head FROM: Paris
@head TO: Secretary of State
@num 3710
@date April 5, 1 a.m.
@head NIACT
@left LIMIT DISTRIBUTION

URGENT. I was called at 11 o'clock Sunday night and asked to come immediately to Matignon where a restricted Cabinet meeting was in progress.

French report Chinese intervention in Indochina already fully established as follows:

First. Fourteen technical advisors at Giap headquarters plus numberous others at>>
</page>

## Your answer

Exactly this, and nothing else:

<page>
the page; an empty page: [[EMPTY]]
</page>
<slips>
one JSON line for each slip, or nothing
</slips>
<notes>
places you are not sure of and anything odd, in a few words, or nothing
</notes>
