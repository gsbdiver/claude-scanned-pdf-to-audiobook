#!/usr/bin/env python3
"""pick_audit.py WORKSPACE --pages 7-86,97-143 [--n 12] [--prefix V2-] [--seed N] [--into OTHER_WS]
Draws random body pages for the blind audit and copies their half-page images to WORKSPACE/audit/img (or OTHER_WS/audit/img, so
two books can be graded by the same reader in one go). Uses the date as the seed unless one is given, and prints the pages."""
import argparse, datetime, random, shutil
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("--pages", required=True); ap.add_argument("--n", type=int, default=12); ap.add_argument("--prefix", default=""); ap.add_argument("--seed"); ap.add_argument("--into")
a = ap.parse_args(); P = []
for part in a.pages.split(","):
    x, _, y = part.partition("-"); P += range(int(x), int(y or x) + 1)
random.seed(a.seed or datetime.date.today().isoformat()); S = sorted(random.sample(P, min(a.n, len(P)))); D = Path(a.into or a.ws) / "audit"
(D / "img").mkdir(parents=True, exist_ok=True); (D / "key").mkdir(exist_ok=True)
for p in S:
    for h in "ab": shutil.copyfile(Path(a.ws) / "img" / f"p{p:03d}{h}.jpg", D / "img" / f"{a.prefix}{p:03d}{h}.jpg")
print("audit pages:", *S)
