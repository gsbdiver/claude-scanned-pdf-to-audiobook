# Brief for second readers of an audiobook script

The voice's own check, listening back, finds what the voice says wrong. It cannot find what the script says wrong. In two dozen volumes that
had been read once in full by the one who made the script, and many of which had passed every listening test, fresh readers found between
9 and 200 places in each where a listener is misled. Nearly all were of one kind: a bracket, a dash or a quotation mark was the only sign of how the
sentence hangs together, and in speech it had become a comma or nothing.

**When:** after `make_script.py`, before the voice starts. Volumes that did it later spoke forty minutes to three hours of sound twice.
**How many:** one reader for about 15,000 words of speech. Larger shares are read less closely.
**Cost seen:** 250,000 to 500,000 tokens a reader, about ten minutes, all of them side by side. Ask before starting helpers if the user has not agreed to them.
Without helpers, leave the text for a while and read the files yourself with the list below.

**Prepare:** `python pairs.py book.md book.json pairs.txt readers 4` writes the whole comparison to `pairs.txt` and four shares to `readers/reader1.txt` ... `reader4.txt`: the spoken words once,
with `|` where the voice ends a sentence and `//` for a longer pause, and the print in ⟨ ⟩ wherever it has a bracket, a dash, a quotation mark, dots or another word.
Paragraphs in which print and speech agree are left out. Copy the sections that are recorded into the same folder, read-only.

## The prompt

You are the second reader of an audiobook script that a computer voice will record. The book is TITLE. Your share is the file READERS/readerN.txt; read all of it from top to bottom.
It shows the words the voice will say, exactly, with `|` where it ends a sentence and `//` for a longer pause. Where the printed book has something else (a bracket, a dash,
quotation marks, dots, another word), the print stands behind it in ⟨ ⟩. The print was proofread against the scans: treat it as right. The listener has only the speech, no page, and hears it once.

I want the places where a listener would be misled or lose the sentence. Look at every bracket, every dash and every pair of quotation marks with that eye.

1. A bracket or dash that became commas and changed who is who or what belongs to what: "the DCM, Harkins, Brent" (Harkins became the deputy chief of mission); "General Vy retreated to
   Dalat, and Bao Dai's Imperial Guards, then left the country"; "the Under Secretary, General Le May" (two men become one).
2. Quotation marks that carried the sense: "made clear that no advantage has not been posed as a condition"; somebody else's "I" or "we" inside a telegram whose writer is "I".
3. A list between commas whose members hold commas themselves; a list number or letter that hangs on the sentence before it, or is heard as a quantity or a word ("supporting Ho and three, Bao Dai"; "I, a mature American").
4. A word, number, date, name or negation lost, added or changed; a wrong expansion of an abbreviation or of telegram shorthand; an abbreviation nobody explains.
5. Two sentences that run together (often after an abbreviation), a sentence cut in the middle, a comma the typist of a telegram left out: "assassination of Nhu and Can keeping President Diem in office".
6. Numbers a listener takes wrongly: two that meet ("in 1961 65 men"), the number of a telegram heard as a year or a quantity, a day before a noun ("the 1 April meeting" is heard as "the only April meeting").
7. Pointers that mean nothing to the ear ("see figure on next page"); in the descriptions of maps, tables and charts, which are our own words, anything one cannot follow or that contradicts the text.
8. If you look into book.json: verbs that sound like nouns (INcreases, CONduct) and the like, and commas that `breaths.txt` puts where they change the sense.

Not faults: missing quotation marks where the sense is clear; brackets that became commas where the sentence still reads well; "US" without stops; "Note: ... End of note."; an
abbreviation in brackets left out after its full name; odd grammar and spelling of the original authors; matters of taste. Be strict: only places where the ear really suffers.

Report as a Python file READERS/RN.py, in the order of the book, one entry for each place:
`E("section", "old", "new", "why, in a few words")`
"old" is copied exactly from the section file SECTIONS/section.md (not from the speech) and long enough to stand there exactly once; "new" is what should stand there for the ear. Change only
punctuation, joining words or the place of a bracket, never the authors' words; in our own descriptions you are free. Good changes: a semicolon, a colon or a full stop instead of the bracket;
"that is"; a bracket with a sentence of its own moved behind the sentence it interrupts; "quote ... unquote" where the marks carry the sense; "first, ... second, ..." for (1) and (2). If you are not sure
that it is a fault, begin "why" with "unsure:". At the end run `python earswaps.py SECTIONS READERS/RN.py`: it names every "old" that does not stand there exactly once; mend those.
Change no other file, start nothing heavy, start no helpers of your own. Your answer: the number of entries, the five that matter most, and one line that says what you read completely.

## Afterwards

Read every entry yourself; three in four, or nearly all of them, are worth taking. Strike out the others, then `python earswaps.py SECTIONS READERS/R*.py --write` puts them into the sections for the
ear. The book itself, `book.md` and the EPUB, is not touched. Make the script again and look at `python changed.py OLD.json NEW.json`.
