#!/usr/bin/env python3
"""textcheck.py PDF -- decide whether a PDF's embedded text layer is usable, or whether
to fall back to Tesseract OCR. Many scans carry a poor text layer that looks fine on one
page but is corrupted on others; this samples the whole layer and scores its dictionary
validity. Run this FIRST on any new PDF."""
import sys, subprocess, re
from lexicon import known

pdf = sys.argv[1]
info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
m = re.search(r"Pages:\s+(\d+)", info); n = int(m.group(1)) if m else 0
txt = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
chars = len(txt.strip())
toks = re.findall(r"[A-Za-z]{2,}", txt)
ratio = (sum(1 for t in toks if known(t)) / len(toks)) if toks else 0.0
print(f"pages={n}  embedded-text chars={chars:,}  alpha-tokens={len(toks):,}  dict-validity={ratio:.1%}")
if chars < 120 * max(n, 1):
    print("VERDICT: little or no embedded text -> image-only scan; use Tesseract OCR (scripts/ocr_driver.sh).")
elif ratio >= 0.93:
    print("VERDICT: clean text layer -> extract with scripts/textlayer.sh (fast, no OCR); still run the spell-gate.")
else:
    print(f"VERDICT: text layer too corrupted ({ratio:.0%} valid) -> use Tesseract OCR for quality (scripts/ocr_driver.sh).")
