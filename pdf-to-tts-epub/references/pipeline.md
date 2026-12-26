# Pipeline runbook (exact commands)

Every script locates its siblings automatically, so you can run them from any directory. Below, `scripts/` is the skill's
scripts folder and `work/` is a scratch directory you choose.

## 0. Dependencies

```
# macOS
brew install tesseract poppler hunspell
# Debian/Ubuntu
apt-get install -y tesseract-ocr poppler-utils hunspell-en-us
```

If your hunspell dictionary is in a non-standard place, point the pipeline at it:

```
export PPTTS_DICT_DIR=/path/to/folder-with-en_US.dic
```

## 1. Triage the PDF

```
python3 scripts/textcheck.py doc.pdf
```

Reads: `pages=...  embedded-text chars=...  dict-validity=...%` then a VERDICT line.

- `image-only` or `text layer too corrupted` -> OCR (stage 2).
- `clean text layer (>= 93%)` -> extract with `bash scripts/textlayer.sh doc.pdf "$WS"` (writes `pages_txt/p-NNN.txt` just like the OCR driver, so stages 3-9 are identical) and skip OCR; still run the spell-gate (stage 7). On rough archival scans, OCR almost always wins; when unsure, OCR.

## 2. OCR (resumable; loop until complete)

```
WS=work/mydoc
N=$(pdfinfo doc.pdf | awk '/^Pages:/{print $2}')
until [ "$(ls "$WS"/pages_txt/*.txt 2>/dev/null | wc -l)" -ge "$N" ]; do
  bash scripts/ocr_driver.sh doc.pdf "$WS" 40 4
done
ls "$WS"/pages_txt | wc -l     # should equal N
```

Arguments: `ocr_driver.sh <pdf> <workspace> [budget_secs=40] [parallel=4]`. PNGs land in `$WS/pages_png`, text in
`$WS/pages_txt/p-NNN.txt`. Safe to interrupt and rerun; finished pages are skipped. Tune `budget_secs` to your environment's
per-command time cap and `parallel` to the CPU count.

## 3. Write spec.py

Copy `examples/spec-template.py` to `work/mydoc.spec.py` and fill in TITLE/SUBTITLE/CONTEXT, the CHAPTERS page ranges (read
the OCR'd front matter and contents page to get them right), DROP_PAGES for cover/blank/pure-footnote pages, and any EXTRA
rules you already know you need. Leave GARBLE_THRESH at 0.74 unless the document is unusually clean or unusually rough.

## 4-8. Assemble, fix, gate, build (one shot)

```
bash scripts/build_doc.sh "$WS" work/mydoc.spec.py mydoc work/out [work/fix_mydoc.py]
```

This runs, in order:

1. `ppasm.py spec WS out.md` - assemble + page/line/token garbage detection.
2. `wordfix.py out.md fix_mydoc.py` - per-document fixes (only if you passed a fix module).
3. `wordfix.py out.md scripts/fix_common.py` - generic fixes.
4. `fuzzfix.py out.md` - dictionary-validated confusion repair.
5. `wordfix.py out.md scripts/fix_common.py` - generic fixes again (catch newly joinable words).
6. `build_epub.py --md out.md --out out/mydoc.epub`.

and prints: `spell:` non-word count, `words` count, and the `gate:` result.

To run a single stage by hand (for debugging), use the same commands individually; remember to
`export PYTHONPATH=scripts` so the helper imports resolve, or just call them through `build_doc.sh`.

## 7 (detail). Drive the spell-gate to zero

```
python3 scripts/spell.py work/out/mydoc.md
```

Work the **lowercase** group to empty: whitelist legitimate names (edit `scripts/whitelist.py`, `PROJECT` block), fix true
errors (extend `fix_common.py` or the per-doc fix module, or add a missing confusion pair to `fuzzfix.py`), then re-run
`build_doc.sh`. Never hand-edit the Markdown. See `spell-gate.md`.

## 9. Proofread gate + human read

```
python3 scripts/proofread.py work/out/mydoc.md   # exits non-zero on HARD defects
```

Drive HARD to zero, eyeball every advisory item, then read each chapter end to end and verify section coverage against the
document's own outline. Add any fix to the right module and re-run from stage 4. See `proofreader-checklist.md`.

## Deliver

Copy `mydoc.epub` and `mydoc.md` to the output folder and present them. State the measured grade (`measured-grade.md`) and any residual issues.
```
