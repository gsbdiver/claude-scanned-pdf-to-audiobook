# Sample: table converted to a one-sentence summary

Read aloud, a table of numbers is noise. Replace it with one or two sentences that state what the table is and its main
takeaway, and delete the raw rows. Include figures only where you can read them confidently; round and hedge.

## Before (raw OCR survived as number-soup)

```
Combat Sorties, II Corps, Apr-Jun 1965

           Apr     May     Jun
US         3,604   4,118   4,802
VNAF       1,210   1,188   1,225
Total      4,814   5,306   6,027

Source: SECRET NOFORN, COMUSMACV msg DTG 021430Z Jul 65.   a/  b/
```

This block hits several gate checks at once: a classification marker ("SECRET NOFORN"), footnote letters (" a/ b/"), and a
dense run of bare numbers that a line-based scan reads as prose.

## After (one-sentence summary)

A table of II Corps combat sorties from April to June 1965 shows US sorties rising from about 3,600 to 4,800 while South
Vietnamese Air Force sorties held roughly steady near 1,200, for a combined total climbing from about 4,800 to 6,000.

## How it was done

A `spec.py` `EXTRA` rule matched the table block from its title to a tight end anchor (the source line) and replaced the whole
thing with the summary sentence:

```python
(re.compile(r"(?s)Combat Sorties, II Corps.*?Jul 65\.\s*a/\s*b/"),
 "A table of II Corps combat sorties from April to June 1965 shows US sorties rising from "
 "about 3,600 to 4,800 while South Vietnamese Air Force sorties held roughly steady near 1,200, "
 "for a combined total climbing from about 4,800 to 6,000.")
```

Note the **tight end anchor** ("Jul 65. a/ b/"): without it, a greedy `.*?` could run to a later occurrence of a similar
phrase and delete an entire section (failure mode 3). After adding the rule, confirm the document's length dropped by about
the size of the table, not more.

## Faithfulness check

Every figure in the summary ("3,600", "4,800", "1,200", "6,000") is rounded from a number that was legible in the OCR. The
trend words ("rising", "held roughly steady") describe what those numbers actually do. Nothing was inferred beyond the table.
If the June column had been illegible, the correct summary would say "rising through May (June figures illegible)" rather
than invent a value.
