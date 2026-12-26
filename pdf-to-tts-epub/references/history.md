# What changed from version to version

- **5.1** (2026-12-25) Narration for books that are not about Vietnam. The rules were tried on twelve others: Sherlock Holmes, Huckleberry Finn, Moby-Dick, Pride and Prejudice, The Origin of Species, The Souls of Black Folk, Grant's memoirs,
  The Federalist, Keynes, Russell, two government reports on the first atomic bombs. New `everyday.py`: pounds and shillings, feet and inches, weights, signs, titles and first names cut short, kings, Roman numbers to 399, states and postal codes, old printing ("D. C.", "per cent.", "Gen'l"),
  blanks in forms, words in alphabets the voice cannot read (left out and reported). `say.py` asks what kind of book it has (`about()`): "Hue", "Don", "Jean", "Mobile", "SEA" are Vietnamese, French or acronyms only in a book on Vietnam.
  Compounds have the stress on the first part ("ROCK-pigeon"). A sound that fits no word is reported and no longer stops the run. 51 new examples. In the texts of the 49 volumes 143 paragraphs of 47,658 come out differently, all read.
  Pages: `prep_pages.py` evens out paper that is not white (a page of an old book on brown paper gave nothing but debris before), takes a second reading of its own where the PDF has no text layer, and cuts no line off a scan without margins. Pages of the Pentagon Papers come out exactly as before.
- **5.0** (2026-12-25) After the last of the 49 volumes. Narration: the mends that some forty recordings had made in their own copies are merged into one `say.py`, `cablese.py`, `sentences.py`, `make_script.py`, compared with the old rules over all 49 texts
  (47,658 paragraphs; every kind of change read) and guarded by about 190 examples (`saytest.py`). New: `grammar.py` (that, will, close, increase ...), `english_sounds.py` (474 ordinary words the voice's dictionary has wrong), 2,200 names, list letters and numbers as phrases
  of their own, notes moved out of the way of quotations; checks before the voice (`scriptcheck.py`, `soundcheck.py`, `nothinglost.py`, `pairs.py`, `firstused.py`), text for the ear (`forear.py`, `earswaps.py`), second readers (`second-reader-brief.md`), several recorders with a
  listener beside them (`worker.py`, `roll.py`), `smallwords.py`, `insert.py`. Text: `arrived.py`. Twelve smaller tools went into these: names, names2, golds, spoken, readout, brackets, gaps, risky, odd, stumbles, check_first, relisten.
- **4.9** (2026-12-24) The API route as it was really run: 15 volumes, 2,745 pages, 47 minutes, 6 to 7 cents a page, no wrong word in 75,604 on 228 blind pages. Signs between figures are spoken.
- **4.8** (2026-12-24) Telegram shorthand in words, acronyms that are on no list, unit and telegram numbers; a joiner for kits.
- **4.7** (2026-12-24) Kits: proofreading handed to another agent. Lists, corps, signatures, long sentences.
- **4.5, 4.6** (2026-12-23) Volumes of original documents, footnotes, one list of names for a whole set, small patches for large audiobooks.
- **4.0 to 4.4** (2026-12-23) Every page proofread against its picture, a measured grade, the audiobook; a check for dropped pages.
- **3.1** (2026-11-01) Numbers, names and acronyms are no longer deleted before the gates see them. Rebuild anything made with version 3: a search for a year such as 1965 tells.
- **1 to 3** (May and June 2026) The fast route.
