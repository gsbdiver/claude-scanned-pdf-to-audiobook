#!/usr/bin/env bash
# textlayer.sh <pdf> <workspace>
#
# FAST PATH for PDFs whose embedded text layer is CLEAN (use only when textcheck.py says so).
# Extracts the existing text layer one page at a time into the SAME layout that
# ocr_driver.sh produces -- workspace/pages_txt/p-NNN.txt -- so every downstream stage
# (ppasm.py assembly, fix passes, spell-gate, build_epub) consumes it identically.
#
# Do NOT use this on a corrupted text layer; OCR with ocr_driver.sh instead. When in doubt, OCR.
# Resumable: re-running skips pages already extracted.
set -uo pipefail
PDF="$1"; WS="$2"
mkdir -p "$WS/pages_txt"
N=$(pdfinfo "$PDF" | awk '/^Pages:/{print $2}')
if ! [[ "$N" =~ ^[0-9]+$ ]]; then
  echo "textlayer.sh: could not read a page count from '$PDF' -- is it a valid PDF?" >&2
  exit 1
fi
for i in $(seq 1 "$N"); do
  pp=$(printf "p-%03d" "$i")
  [ -s "$WS/pages_txt/$pp.txt" ] && continue
  pdftotext -layout -f "$i" -l "$i" "$PDF" "$WS/pages_txt/$pp.txt" 2>/dev/null || true
done
echo "extracted $(ls "$WS"/pages_txt/*.txt 2>/dev/null | wc -l) / $N pages from the embedded text layer"
