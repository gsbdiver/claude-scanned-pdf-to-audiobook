# The spell-gate

**Since 4.0 this is a gate, not the grade.** It counts words that do not exist. It cannot see a dropped year or a wrong word that is a
real word: it gave A- to a book with 13 errors in every 1,000 words. The letter below is only this gate's own score; the grade
reported to the user comes from `measured-grade.md`.

The spell-gate answers one question precisely: *what fraction of the words in this
document are not real words?*

## How it works

`spell.py` tokenizes the Markdown (ignoring heading marks and emphasis), then checks each alphabetic token against the
shared dictionary from `lexicon.py`. `lexicon.py` expands the hunspell `en_US` affix rules over the stem list to about
165,000 surface forms, and merges in `whitelist.py`. The same `known()` is used by `fuzzfix.py` and the assembler, so all
three stages agree on what counts as a word.

`known()` also accepts possessives (`policy's`), and hyphenated/compound tokens whose every part is itself known or numeric.

## The gate's score

The score is the share of non-word **occurrences** among all word tokens:

| Grade | Non-word share |
|------|----------------|
| A    | 0.00%          |
| A-   | <= 0.85%       |
| B+   | <= 1.5%        |
| B    | <= 2.5%        |
| B-   | <= 4.0%        |
| C+   | > 4.0%         |

`spell.py` prints this automatically:

```
NOT in dictionary: 0 distinct, 0 occurrences (0.00%)  grade~A
```

## Reading the four groups

The report splits non-words into four buckets, because they need different handling:

- **ALL-CAPS** (e.g. `MACV`, `COMUSMACV`): almost always real acronyms. Legitimate ones go in the whitelist; OCR garble in
  all-caps headings (e.g. `CONSCLIDATION`) gets fixed.
- **Capitalized** (e.g. `Westmoreland`, `Haiphong`): proper nouns and sentence-starts. Legitimate names go in the whitelist;
  misspelled names and capitalized misspellings get a per-document fix. Since 3.1 fuzzfix skips capitalized tokens,
  and spell.py prints its one-swap suggestion beside each one (`Secrelary->Secretary?`); apply it only when it is right,
  never to a name.
- **Capitalized, OCR-noise shapes** (e.g. `TlIE`, `CONFIDENTlAL`, `Aeeae`): capitalized tokens with a junk shape. Usually
  noise, occasionally an unusual real name, which is why 3.1 keeps them; check the page, then fix or whitelist.
- **lowercase**: this is where genuine OCR errors concentrate. **Drive this group to empty.** A lowercase non-word is almost
  never a legitimate word the dictionary lacks (those are rare and go in the whitelist's REAL/BRITISH blocks); it is almost
  always something to fix.

## The workflow to zero

For each lowercase non-word, in priority order:

1. **Is it a real word the bare dictionary lacks?** (a compound like `nationbuilding`, a British spelling like `colour`).
   Add it to `whitelist.py` (`REAL` or `BRITISH`). Do this sparingly and honestly; do not whitelist garbage.
2. **Is it a correctly spelled name/place/acronym?** Add it to `whitelist.py` `PROJECT` block.
3. **Should `fuzzfix` have caught it?** If it differs from a real word by a single systematic confusion not yet in `CONF`
   (say the scanner renders "w" as "vv"), add the pair to `fuzzfix.py`. This fixes the token *and* helps every future
   document.
4. **Otherwise it is a one-off or multi-character garble.** Add `wrong: right` to `fix_common.py` (if it is a universal
   misspelling) or to the per-document `fix_<id>.py` (if it is specific to this document's names/terms).

Then **re-run `build_doc.sh`** and re-check. Iterate until the lowercase group is empty. Never hand-edit the Markdown: the
next regeneration would overwrite it, and the underlying bug would resurface on the next document.

## Honesty rules for the gate

- Do **not** whitelist a token just to silence the gate. Whitelisting is for words that are genuinely correct.
- Do **not** invent a reading to make a non-word disappear. If a token is unrecoverable, flag it (`(unclear)`) and accept the
  small hit to the count; explain it in your closing note.
- A real A means every lowercase token is a real word. A faked A (garbage whitelisted) is worse than an honest B-.

## When A is not reachable

Faint photostats, multi-generation carbons, and heavy handwriting have a floor of unrecoverable tokens. Push as far as the
pipeline honestly goes, report the true grade, and say why. Example closing note: "B-; this is a second-generation photostat
and about 3% of words are not confidently recoverable without the original document."
