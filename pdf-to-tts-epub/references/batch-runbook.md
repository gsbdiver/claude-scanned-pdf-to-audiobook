# Processing many PDFs reliably

When converting a series (a multi-volume set, a folder of reports), the work is the same per document; the discipline is in
making it resumable and verifiable so nothing is silently skipped or mislabeled.

## Layout

```
work/
  <id>/pages_txt/p-NNN.txt    # OCR output, one folder per document
  <id>.spec.py                # the per-document spec
  fix_<id>.py                 # optional per-document fixes
out/
  <id>.epub  <id>.md          # deliverables
```

Keep one workspace folder per document so OCR can resume independently.

## OCR all documents (resumable)

OCR is the slow part. Loop each document to completion before assembly; the driver skips finished pages, so re-running is
cheap and safe after an interruption.

```
for pdf in inbox/*.pdf; do
  id=$(basename "$pdf" .pdf); WS=work/$id
  N=$(pdfinfo "$pdf" | awk '/^Pages:/{print $2}')
  until [ "$(ls "$WS"/pages_txt/*.txt 2>/dev/null | wc -l)" -ge "$N" ]; do
    bash scripts/ocr_driver.sh "$pdf" "$WS" 40 4
  done
done
```

In a sandbox with a per-command time cap, each `ocr_driver.sh` call processes as many pages as fit in `budget_secs` and
exits; the `until` loop simply calls it again. Large documents take many calls. That is expected; do not try to OCR a
1,000-page volume in one shot.

## Assemble + gate each document

```
for pdf in inbox/*.pdf; do
  id=$(basename "$pdf" .pdf)
  fix=""; [ -f work/fix_$id.py ] && fix="work/fix_$id.py"
  bash scripts/build_doc.sh work/$id work/$id.spec.py "$id" out "$fix"
done
```

Then, per document, drive the spell-gate lowercase list to empty and run the proofread read (these need judgment; do not
batch them blindly).

## Verification (do this, it catches the expensive mistakes)

- **Coverage:** for each document, confirm every section/subsection in its outline appears in the output, in order, with real
  body text. This catches the merged-heading misfile (failure mode 1).
- **Titles and page counts:** if you have a manifest (a table of volumes with page counts), check each output's page span and
  title against it. A title rotated onto the wrong volume is easy to make and hard to notice later; a page-count cross-check
  catches it.
- **Inventory:** confirm the set of output files exactly matches the set of inputs (no missing, no extra, no duplicate from a
  renamed rebuild).
- **Gate sweep:** collect the `spell.py` grade for every document so you can report the set honestly (which reached A, which
  are capped lower and why).

## Naming

Follow whatever naming convention the user has given for the series, exactly. If a manifest exists, the output names should
match its identifiers. Decide names from the manifest, not from the OCR'd title (which may be garbled or rotated).

## iCloud / network folders

If the output folder is an iCloud or other synced/offloaded folder, writing a file directly there can occasionally produce a
zero-byte file, and deleting a synced file from a sandbox may be blocked. Write to a local scratch folder first, then copy
into the output folder, and verify the copied file's size is non-zero. If a file needs deleting and the sandbox cannot, ask
the user to delete it.
