# Recording the book as an audiobook

`scripts/narrate/` turns a finished book into one .m4b with chapters, read by the open Kokoro voice (`am_michael` unless the user chose another), with no account or fee.
Used for 49 volumes, 317 hours; its rules were also tried on the text of twelve other books. Record only a book that has been graded: every error left in the text is read out loud.

Most of the work is not the voice. A faultless text read out exactly as printed still misleads, because brackets, dashes, quotation marks, numbers and abbreviations carry
sense that only the eye gets. Everything before the voice takes minutes; everything found after it costs hours of sound spoken twice. So keep the order below.

## Install (once per machine)

```
uv venv --python 3.12 v && . v/bin/activate          # misaki does not install on Python 3.13
pip install "misaki[en]" kokoro-onnx num2words soundfile sherpa-onnx jiwer rapidfuzz cmudict mutagen
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
pip uninstall -y spacy-curated-transformers curated-transformers curated-tokenizers     # they pull in torch and then fail without it
python scripts/narrate/saytest.py                    # must end with "0 differ"
```

Model files: `kokoro-v1.0.onnx` and `voices-v1.0.bin` (kokoro-onnx releases, `model-files-v1.0`) in `$KOKORO_DIR`, and for the listener `sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8`
(sherpa-onnx releases, `asr-models`) in `$PARAKEET_DIR`. The voice itself needs only kokoro-onnx, numpy and the two Kokoro files, so it can run on a faster machine than the one that prepares the script.

A thousand words are seven and a half minutes of sound. Two processors speak 1.8 to 2.4 times as fast as real time, four cores of a recent MacBook nearly five times.
A worker grows to 1.7 GB in two hours, a listener takes 1.6: with 8 GB, two workers and one listener, or two listeners when nobody records (`LB_THREADS=1` for each: twice as fast as one with two threads, 14 hours of sound in 95 minutes).

## The order of work

**1. Sections.** Cut the book into one Markdown file for each section (`v01.md`, `v02.md`, ...), headings included, with a short spoken title before the first. A complete audiobook has the front matter that
reads as text (summary, chronology). Cut a long chronology by years or months, so that a listener can skip. More than 5,000 words are too long for one chapter mark.
These copies are the text for the ear. The book itself is never changed for the ear, and every departure is kept in a file (step 5).

**2. Text for the ear.** `python forear.py v*.md` lists changes of form a voice needs ("on 1 November" is heard "on one November", "the 1 April meeting" "the only April meeting", numbered points inside a
sentence), `--write` makes them. By hand: descriptions of tables and charts in sentences one can follow without the page, no "see figure on next page", one sentence at the start of a chronology if its column of
references is left out. Footnotes worth hearing stand as `[Note: ...]` (then `[Note, continued: ...]`) and are announced and closed once. A line `---`, or a row of dots or stars alone, is a silence of 1.5 seconds.

**3. Names and terms** go into `say_project.py` beside the sections (its format stands at the top of `say.py`): SOUNDS for names, LETTERS for acronyms, FIRST for plain swaps, BREATHS for commas only the voice needs,
`CABLE = True` for a volume of telegrams in shorthand. Look a name up instead of guessing: the index of the book, the State Department's Foreign Relations volumes, the Library of Congress list
"Say How?". `english_sounds.py` (ordinary words the voice's dictionary has wrong) and `vietnam_names.py` (2,200 names of the Pentagon Papers) are loaded by themselves; a volume's own list goes before them.
`make_script.py` says first what kind of book it takes it for: a book on Vietnam, where "Hue", "Don" and "SEA" are a city, a general and Southeast Asia, or another, where they are not. If it is wrong, put `VIETNAM = True` or `False` into `say_project.py`.

**4. The script and its checks.** None of them needs the voice; all together take a few minutes a volume.

| Command | What it shows |
|---|---|
| `make_script.py book.json v*.md` | makes the script; prints what it puts right (labels, notes, run-on quotations); `breaths.txt` lists the commas it puts into sentences of more than 16 seconds |
| `scriptcheck.py book.json` | stops lost between text and sound, pauses in the wrong place, signs left over, doubled words, an "A" said as the article, sentences without a breath |
| `soundcheck.py book.json --names` | words the voice's dictionary says differently from the CMU dictionary, compounds with the wrong stress, names nobody has looked up, words in capitals spelled or said as words |
| `hetero.py book.json` | one spelling, two sounds (use, lead, close, bases): which one it will be, and where |
| `nothinglost.py book.md book.json` | paragraphs and words that are printed and not spoken, or the other way round |
| `firstused.py v*.md` | lines of `say_project.py` that never fire or fire twice |

Answer every line: a real fault, or known and harmless. A fault with a cause in a rule is mended in the rule, not in the sentence, and gets an example in `saytest.txt`.

**5. Read it once as it will be spoken,** from top to bottom: `python pairs.py book.md book.json pairs.txt readers 4` puts print and speech side by side. Then second readers:
`references/second-reader-brief.md`. This step finds more than all listening afterwards. `python earswaps.py sections swaps.py --write` puts their changes and yours into the sections; make the script again and repeat step 4.

**6. Record.** `python render.py book.json wav --budget 160`, again and again until it prints "0 min left": every finished phrase is kept, so nothing is lost when a call ends, and after a change only the
changed phrases are spoken. Where programs may go on between calls, start two workers and the listener instead, each detached (`setsid nohup ... &`):
`python worker.py book.json wav 1`, `python worker.py book.json wav 2back` (from the end), `python roll.py plan.json`. The workers notice a new `book.json` by themselves; `roll.py` packs and hears each part as soon as it is spoken, so a fault that
comes back in every part is known after the first hour. The plan (parts of 30 to 50 minutes, their chapter marks) is described at the top of `pack.py`.

**7. Listen back.** `roll.py` has done it, or: `python pack.py plan.json wav parts`, then `python listen_back.py "parts/Part 1.m4a" wav/v01.json wav/v02.json --heard "lb/Part 1.json"` for each part, and
`python smallwords.py plan.json lb wav` (a "not" that was swallowed or added, years, "in" for "and"). Look at every TWICE, NUMBER, LOST and NOT line and find its cause before going on. The listener errs too: `second_hearing.py`
plays every doubtful stretch again, `bit.py "words" 0 99` one phrase alone, `hear.py book.json wav 3 "REGEX"` the first phrases that match. `lengths.py`, `holes.py` and `short_phrases.py` find phrases broken off, dragged out
or too short to be understood.

**8. Mend.** Change the rule, the list or the section, make the script again, look at `python changed.py old.json book.json`, render, and hear only what is new: `python hearnew.py old.json book.json wav`. With the WAV files still there, delete the parts
that hold a changed section and pack again. Without them `repair.py` swaps the changed sentences inside the finished parts. Then `listen_back.py ... --changed OLD_LOGS`.

**9. The book.** `python book.py plan.json parts "Name.m4b" --prefix --cover cover.jpg` (leave `--prefix` off when the chapter marks already begin with the number); `cover.py` makes a plain cover;
`python chapcheck.py "Name.m4b"` prints what is heard at the start of every chapter beside its title, `chapnum.py` only the numbers that do not agree. Where a file may not exceed 400 MB, set `"rate"` in the plan (64k from 12 and a half hours).

**10. After delivery.** `delta.py` carries a correction of a few sentences as a few megabytes instead of the whole file. A passage that was left out altogether is spoken by itself and put into the finished file with `insert.py`.

## What the rules know, and what they cannot know

`saytest.txt` holds about 180 lines of print with what is said for each: years, dates, money, ranges, units, aircraft, telegram numbers, estimates, paragraphs and subparagraphs, brackets, unlisted acronyms, names in capitals, shorthand, and what ordinary books print. When a new book has a form that is missing there,
try it with `python -c "from say import *; print(plain(say('...')))"`, mend the rule, add the line, run `saytest.py`.

No rule can know these. They are what steps 2 and 5 are for:

- What a bracket or a dash means: "the DCM (Harkins, Brent)". Give it a colon, semicolons, "that is", or move a bracket with a sentence of its own behind the sentence it interrupts.
- Quotation marks that carry the sense, and an "I" or "we" that is somebody else's: say "quote ... unquote".
- A list whose members hold commas; numbered points in a running sentence: "first, ... second, ..." is understood, "two, ... three, ..." is heard as a quantity.
- A comma the typist of a telegram left out. Two sentences that run together after an abbreviation or a source.
- Two numbers that meet ("in 1961 65 men", "50,000 and 148,000"): put a word or a noun between them. The number of a telegram in mid-sentence ("Saigon's 130"): "Saigon's telegram 130".
- A name joined to another by a hyphen: "the Sect-Diem fight" is heard "the sexiem fight", "Rusk-Nilsson conversation": "and", or a space.
- Whose names are Jean, Georges or Laurent. The voice's dictionary knows both; it takes the English one.

## How the voice behaves

- **A list letter or number needs a phrase of its own.** In one breath "C. Casualties" is heard "See casualties", "4. Industry" "for industry", "Two. Three battalions" "23 battalions" (60 of 128 trials wrong, 5 of 128 when apart). `make_script.py` parts them by
  itself; other words that need it ("Memorandum. | Secret. | Subject: ...") go into `split.txt`. The letter E is the exception: apart it is heard "Lee", so it stays in one breath with its words.
- **Very short phrases are its weakest place.** A last sentence of one word (a signature) is said together with the sentence before it. Ask `short_phrases.py` what is heard of the others.
- **It pauses where the mark is, and nowhere else.** A stop that is lost between text and sound joins two sentences; a stop after "Mr." or an initial breaks a name. No transcription shows a pause, so `scriptcheck.py` compares the marks and `cut()` in `sentences.py` knows initials and titles.
- Between two hard sounds "in" is heard "and" ("promptly and in force", "language in Security Council drafts"). Stress does not help, a comma before it does.
- It can speak 510 sounds at once; `scriptcheck.py` lists what is long, `BREATHS` puts a comma there.
- A sound given in SOUNDS must have as many words as the name. A sound for a name with a full stop in it ("Dr. Dan") breaks apart; give it for "Dan".
- "that", "will", "close", "increase", "progress" and their like are said by their part of speech. The tagger is wrong once in a few thousand words; `grammar.py` puts right what can be told from the neighbours (about 400 places in 2.5 million words).
- misaki 0.9.4 puts an exact sound on the word after the right one once a marked letter is joined to its full stop. `sentences.py` replaces that function; a sound that cannot be placed is reported by `make_script.py` ("NO PLACE"), and the word is said by the voice's own rules. Keep the replacement when misaki is updated, and run `saytest.py`.

## Mistakes already made

- Findings waved through as noise. "The GVN GVN in disarray" stood in 49 sentences of one book, and one of them had lost a "not". A doubled word is never noise.
- Second readers after the recording instead of before it: in eight volumes between forty minutes and three hours of sound were spoken twice for it.
- A section made with an older script beside sections made with a newer one: names sound different. Remake the script for the whole book and let the voice speak what changed.
- A table lost where the pages were joined, noticed by neither the text checks nor the listener, because the recording said faithfully what the text had. `scripts/arrived.py` finds it in the text.
- A name rule that also hit ordinary words ("Thi" in "This", read "tee-s" through a chapter), a rule for "bases" that is wrong in a book about axioms. `nothinglost.py` and `soundcheck.py` show such things in the script.
- Too many programs at once: the system stops one of them without a word, and a hearing simply ends early. Look for the last line of every hearing ("... words differ"). A worker that was killed leaves its lock behind; its phrase is taken up again after a quarter of an hour.
- Waiting for a recording with `while pgrep -f render.py` inside `bash -c`: the line contains "render.py" and waits for itself.

BookPlayer (free, iPhone) plays the .m4b with chapters, speed and sleep timer; Apple Books on a Mac also takes it.
