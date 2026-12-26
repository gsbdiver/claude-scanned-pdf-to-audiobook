#!/usr/bin/env bash
# Resumable, time-bounded, parallel render(300dpi)+OCR(PSM1) driver.
# Usage: ocr_driver.sh <pdf> <workspace> [budget_secs] [parallel]
set -uo pipefail
PDF="$1"; WS="$2"; BUDGET="${3:-40}"; PAR="${4:-4}"
export OMP_THREAD_LIMIT=1
mkdir -p "$WS/pages_png" "$WS/pages_txt"
N=$(pdfinfo "$PDF" | awk '/^Pages:/{print $2}')
START=$(date +%s)

do_page() {
  local i="$1"
  local pp; pp=$(printf "p-%03d" "$i")
  local png="$WS/pages_png/$pp.png"
  if [ ! -s "$png" ]; then
    pdftoppm -f "$i" -l "$i" -r 300 -png "$PDF" "$WS/pages_png/tmp_$i" 2>/dev/null
    local src; src=$(ls "$WS/pages_png/tmp_${i}"-*.png 2>/dev/null | head -1)
    [ -n "$src" ] && mv "$src" "$png"
  fi
  tesseract "$png" "$WS/pages_txt/$pp" -l eng --psm 1 2>/dev/null
}

pending=()
for i in $(seq 1 "$N"); do
  pp=$(printf "p-%03d" "$i")
  [ -s "$WS/pages_txt/$pp.txt" ] || pending+=("$i")
done

idx=0
while [ "$idx" -lt "${#pending[@]}" ]; do
  for ((k=0; k<PAR && idx<${#pending[@]}; k++)); do
    do_page "${pending[$idx]}" &
    idx=$((idx+1))
  done
  wait
  now=$(date +%s)
  [ $((now-START)) -ge "$BUDGET" ] && break
done

done_n=$(ls "$WS/pages_txt"/p-*.txt 2>/dev/null | wc -l | tr -d ' ')
echo "PROGRESS: $done_n / $N pages (this call +$idx launched)"
if [ "$done_n" -eq "$N" ]; then
  python3 - "$WS" <<'PY'
import sys; from pathlib import Path
ws=Path(sys.argv[1]); pages=sorted((ws/"pages_txt").glob("p-*.txt"))
c="\f".join(p.read_text(encoding="utf-8",errors="replace").replace(chr(12)," ").rstrip() for p in pages)
(ws/"raw_tesseract.txt").write_text(c,encoding="utf-8")
print(f"COMPLETE: raw_tesseract.txt ({len(pages)} pages, {len(c):,} chars)")
PY
fi
