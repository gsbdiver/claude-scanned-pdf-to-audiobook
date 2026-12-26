# Polishing an existing EPUB in place

Sometimes the user already has an EPUB, perhaps from an earlier or rougher conversion, and wants it cleaned up **without**
re-OCR and **without** changing its chapter structure, navigation, or styling. Use the in-place polisher.

## When to use this vs. a full rebuild

- **Use the polisher** when the EPUB's structure is already correct (right chapters, right order, right headings) and you
  only need to clean residual OCR errors, footnote marks, and spacing/word artifacts in the text. It is fast and preserves everything.
- **Rebuild from OCR** (the main pipeline) when the structure itself is wrong (misfiled sections, missing chapters, tables
  transcribed as numbers, no summaries), or when you do not trust the existing text and have the source PDF. The polisher
  cleans words; it does not re-segment the document or summarize figures.

## Measure first

Extract the EPUB's text in spine order and run the gates, so you know the starting grade and what is wrong:

```
python3 scripts/epub2md.py input.epub /tmp/before.md
python3 scripts/spell.py /tmp/before.md
python3 scripts/proofread.py /tmp/before.md
```

`epub2md.py` reads the XHTML files in spine/number order and converts them to plain Markdown-ish text for measurement (it is
a measurement aid, not a rebuild path).

## Polish

```
python3 scripts/epubpolish.py input.epub output.epub
```

`epubpolish.py` opens the EPUB, and for each XHTML file edits **only the text nodes** (never tags, and never the contents of
`<head>`, `<style>`, or `<script>`), applying: `fix_common` PHRASE/REGEX/WORD, token-level junk-scrub, de-spacing,
dictionary-validated `fuzzfix`, and footnote-reference stripping. The source author's punctuation is left as-is.
Character entities are decoded before polishing and `&`, `<`, `>` re-escaped after, so an entity comes back as the
character it encodes (`caf&#233;` as `café`) and no letter beside one is rewritten. The chapter
files, nav, and CSS are preserved byte-for-byte except for the cleaned text. It repackages a valid EPUB.

## Verify

```
python3 scripts/epub2md.py output.epub /tmp/after.md
python3 scripts/spell.py /tmp/after.md      # grade should improve
python3 scripts/proofread.py /tmp/after.md  # HARD should drop toward zero
```

Then spot-read a few chapters in the new EPUB to confirm nothing structural shifted. If a recurring legitimate name is still
flagged, add it to `whitelist.py` and re-run; if a stubborn garble survives, add it to `fix_common.py` (cross-document) and
re-run. As always, do not hand-edit the XHTML.

## Limits

The polisher cannot fix what is not in the text: it will not summarize a table that was transcribed as numbers, will not
recover a missing chapter, and will not re-split a merged heading. Those require the full rebuild from the source PDF.
