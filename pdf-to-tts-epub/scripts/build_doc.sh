#!/usr/bin/env bash
# build_doc.sh  WORKSPACE  SPEC.py  OUTBASE  [OUTDIR]  [FIXMODULE.py]
#
# One-shot build: assemble cleaned markdown from OCR pages -> apply OCR fixes ->
# build EPUB -> report spell-gate count, word count, structural gate.
# Self-locating: finds its sibling scripts regardless of where it is run from.
#
#   WORKSPACE   dir containing pages_txt/p-NNN.txt (produced by ocr_driver.sh)
#   SPEC.py     per-document spec (TITLE/SUBTITLE/CONTEXT/CHAPTERS/DROP_PAGES/EXTRA)
#   OUTBASE     output base name (no extension); produces OUTBASE.md + OUTBASE.epub
#   OUTDIR      output directory (default: ./output)
#   FIXMODULE   optional per-document fix module (WORD/PHRASE/REGEX) applied first
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$HERE:${PYTHONPATH:-}"
WS="$1"; SPEC="$2"; OB="$3"; OUTDIR="${4:-./output}"; FIX="${5:-}"
mkdir -p "$OUTDIR"
MD="$OUTDIR/$OB.md"

python3 "$HERE/ppasm.py" "$SPEC" "$WS" "$MD" || { echo "ppasm failed"; exit 1; }
[ -n "$FIX" ] && [ "$FIX" != "-" ] && python3 "$HERE/wordfix.py" "$MD" "$FIX" 2>/dev/null
python3 "$HERE/wordfix.py" "$MD" "$HERE/fix_common.py" 2>/dev/null
python3 "$HERE/fuzzfix.py" "$MD" 2>/dev/null
python3 "$HERE/wordfix.py" "$MD" "$HERE/fix_common.py" 2>/dev/null
python3 "$HERE/build_epub.py" --md "$MD" --out "$OUTDIR/$OB.epub" 2>/dev/null | sed 's/.*(/  EPUB (/'
echo "  spell: $(python3 "$HERE/spell.py" "$MD" 2>/dev/null | grep -oE 'NOT in dictionary: [0-9]+ distinct, [0-9]+ occ')  |  words $(wc -w < "$MD")"
echo "  gate : $(python3 "$HERE/proofread.py" "$MD" 2>&1 | grep -oE 'HARD CHECKS PASS|[0-9]+ HARD issue' | head -1)"
