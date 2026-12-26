# Proofreading one page of the Pentagon Papers against its picture

{{TITLE}}. A 1968 typescript, declassified in 2011. The finished text will be read aloud as an audiobook to a man who listens to every word, so a wrong word or number matters. You are the careful human proofreader.

## How

**The picture is the authority.** Compare word by word, and every figure digit by digit: dates, message numbers, unit numbers, percentages. Do not paraphrase, modernize, shorten, correct or complete anything from memory, even where you know the document or the event. If the page says something odd or misspells a word, keep it as printed and log it (see "Slips"). What nobody can read (a hole, a stamp over the type) is `[unreadable]`, never a guess. When you have written the page, go over it once more line by line against the picture: no line dropped, none doubled.

## What to leave out

"Declassified per Executive Order ...", the classification line at the top and foot of the page ("TOP SECRET - Sensitive", "TOP SECRET - NODIS", "TS - NODIS" and the like), page numbers, stamps, handwriting.

## Form of the page (plain text)

- One paragraph per line, a blank line between paragraphs. Join the typed lines. Rejoin words hyphenated at a line end; keep the hyphen only where the word really has one (`large-scale`). A gap that the typewriter left inside a word (`o f`, `equival ent`) is closed.
- Quoted passages that are indented on the page start with `> `, every paragraph of them.
- Headings: `## ` for a part or chapter (I. A. U.S. POLICY, SUMMARY, CHRONOLOGY, FOOTNOTES), `### ` for a section (1. Origins of the Viet Minh), `#### ` for a subsection (a. or (1)). Words as printed, underlining left out.
- Each item of a list or outline is its own paragraph, with its number or letter as printed.
- If the first paragraph of the page continues from the page before, start with `<<` (also when it is a quotation: then `<<` alone, without `> `). If the last one runs on to the next page, end it with `>>`. If the last word is split across the page break, write its first part with the hyphen, then `>>`.
- The typewriter had no square brackets: editors' notes stand between slashes, sometimes drawn by hand, like `/and/` or `/sic/`. Write them with square brackets: `[and]`, `[sic]`. Underlined words are written plainly.
- Reference marks of the footnotes (small, raised or underlined numbers, often followed by a slash, such as `12/`): write them as `{12}` directly after the word or mark they follow. The notes themselves, under FOOTNOTES or at the foot of the page: one paragraph each, starting with its number as printed.
- A note at the foot of a page that is marked with an asterisk or a letter: `[[NOTE: text]]` after the paragraph that carries the mark; leave the mark out.
- Dots as printed: `...`. A row of dots that stands alone (something left out of a document) is a paragraph `....`. Dashes: `--`. Straight quotes `"` and `'`.
- A chronology in columns (date, event or document, description): each entry is one paragraph on one line, its cells separated by ` | `. Line the cells up by their first typed lines on the picture, because the machines read down the columns. The column headings are left out.
- A table: `[[TABLE]]`, then each row as one line with its cells separated by ` | `, then `[[SUMMARY: one to three plain sentences that say what the table shows, with its key figures]]`, then `[[END TABLE]]`, each a paragraph of its own.
- A map, chart or diagram: `[[FIGURE: its title, then in one to four sentences what it shows, with the names, places and years on it that matter]]`.
- A word you cannot read with confidence: your best reading inside `[[? ]]`, for example `[[?Throckmorton]]`.
- A page with nothing but a cover, a divider title or a table of contents: write its words in the same way. An empty page: `[[EMPTY]]`.

## This volume

{{NOTES}}

## Slips

Log every clear typing error of the original (not of the machine readings), one JSON line each: `{"printed": "rightest", "meant": "tightest", "context": "under the rightest of restrictions"}`. `printed` must stand in your page exactly as you give it. Only clear slips, not old spelling or style.

## Your answer

Exactly this, and nothing else:

<page>
the page
</page>
<slips>
one JSON line for each slip, or nothing
</slips>
<notes>
places you are not sure of and anything odd, in a few words, or nothing
</notes>
