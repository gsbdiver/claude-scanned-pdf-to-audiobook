#!/usr/bin/env python3
"""pick_strata.py WORKSPACE KINDS.json --seed TEXT [--into audit]

Draws the pages of the blind audit so that every kind of page in the volume is in it. KINDS.json: {"kind": {"pages": "17-20,32-38", "n": 5}, ...}.
Copies the enlarged pictures (zoom/pNNN-*.jpg) and the half-page pictures (img/pNNNa.jpg, b.jpg) of the drawn pages into WORKSPACE/<into>/img,
makes WORKSPACE/<into>/key, writes <into>/sample.json and prints the pages. Same seed, same pages."""
import argparse, glob, json, random, shutil
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("kinds"); ap.add_argument("--seed", required=True); ap.add_argument("--into", default="audit"); a = ap.parse_args()
def ranges(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
K = json.load(open(a.kinds, encoding="utf-8")); random.seed(a.seed); W = Path(a.ws); D = W / a.into; (D / "img").mkdir(parents=True, exist_ok=True); (D / "key").mkdir(exist_ok=True); S = {}
for k, v in K.items():
    P = list(ranges(v["pages"])); S[k] = sorted(random.sample(P, min(v["n"], len(P))))
for p in sorted(x for v in S.values() for x in v):
    for f in glob.glob(str(W / "zoom" / f"p{p:03d}-*.jpg")) + glob.glob(str(W / "img" / f"p{p:03d}?.jpg")): shutil.copyfile(f, D / "img" / Path(f).name)
json.dump({"seed": a.seed, "sample": S}, open(D / "sample.json", "w"), indent=1); print(S); print("pages:", *sorted(x for v in S.values() for x in v))
