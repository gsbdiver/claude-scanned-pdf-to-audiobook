# Sample: what A-grade body text looks like

A side-by-side of raw OCR and the finished, listenable text, to calibrate the target. The cleaned version has zero non-words,
no classification or footnote noise, no page-boundary fragments, and reflowed paragraphs, while preserving the meaning and
the quotation exactly.

## Before (raw OCR, one page)

```
                    TOP SECRET - Sensitive

                          -42-

ce. the JCS recommended a sharp increase in the air
effort. 23/ They argued that the bombing had "not yet
achieved its objm ctives" and that further re-
straint would be read in Hanoi as irresolution. The
Secretary of Defense was more. optimistic, noting that
infiltration had risen despite ROLLING THUNDER. 24/

        Declassified per E.O. 13526, NND 63316
```

## After (cleaned, reflowed)

The JCS recommended a sharp increase in the air effort. They argued that the bombing had "not yet achieved its objectives"
and that further restraint would be read in Hanoi as irresolution. The Secretary of Defense was more optimistic, noting that
infiltration had risen despite ROLLING THUNDER.

## What changed, and why each is safe

- **"TOP SECRET - Sensitive"** and **"Declassified per E.O. 13526, NND 63316"** removed: classification and declassification
  stamps, stripped generically by the assembler.
- **"-42-"** removed: a lone page number.
- **"ce."** at the page top dropped: the tail of a word split across the previous page boundary; a dangling fragment with no
  meaning of its own.
- **"23/"** and **"24/"** removed: footnote reference marks in prose.
- **"objm ctives" -> "objectives"**: an injected space plus an `m`/`e` confusion; `fuzzfix` accepts it because "objectives"
  is the single real-word candidate.
- **"re-\nstraint" -> "restraint"**: a word split across a line break, rejoined.
- **"more. optimistic" -> "more optimistic"**: a scan-artifact period inside a phrase.
- **"ROLLING THUNDER"** kept as written: a real operation name (whitelisted), correctly all-caps in the original.
- The quotation **"not yet achieved its objectives"** is preserved verbatim, with its quotation marks normalized.

Nothing was invented. No digit was altered. The one ambiguous-looking token ("objm ctives") resolved to exactly one real
word, so it was fixed; had it been ambiguous, it would have been left or flagged.
