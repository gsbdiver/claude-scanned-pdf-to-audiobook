#!/usr/bin/env python3
"""list_docs.py WORKSPACE --body 13-15,17-28 [--contents 6-11] [--clean clean] [--skeleton book.json]

After the proofreading of a volume of documents: lists every document (each @new) with its heading lines and first words, beside the
entry of the study's contents list that has the same date. With --skeleton it writes a first book.json for join_docs.py: headings and
opening lines put together from the pages, summaries paired by date. Go through every line of it by hand against the pages: the pairing
is a guess where two documents share a date, the list is sometimes wrong about who wrote to whom, and a heading should be short."""
import argparse, json, re
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("--body", required=True); ap.add_argument("--contents"); ap.add_argument("--clean", default="clean"); ap.add_argument("--skeleton"); a = ap.parse_args()
W = Path(a.ws) / a.clean; MON = "January February March April May June July August September October November December".split()
def ranges(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
def dates(s):
    r = set()
    for m in re.finditer(r"(?i)\b(\d{1,2})(?:st|nd|rd|th)?,?\s+(" + "|".join(MON) + r")\.?,?\s+\(?(\d{4})", s): r.add((int(m[3]), MON.index(m[2].capitalize()) + 1, int(m[1])))
    for m in re.finditer(r"(?i)\b(" + "|".join(MON) + r")\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+\(?(\d{4})", s): r.add((int(m[3]), MON.index(m[1].capitalize()) + 1, int(m[2])))
    return r
def ordinary(s):
    s = re.sub(r"^(?:stamped|handwritten|typed):\s*", "", re.sub(r"[\[\]]", "", s))
    if not s.isupper(): return s
    small = "Of And The To In On By For At From With A An".split(); s = " ".join(w.lower() if w in small else w for w in s.title().split()); return s[:1].upper() + s[1:]
C = []; last = None
for n in ranges(a.contents) if a.contents else []:
    for l in (W / f"p-{n:03d}.txt").read_text(encoding="utf-8").split("\n"):
        m = re.match(r"(\d+|[a-z])\. (.*?)(?: \| page (\S+))?$", l.strip())
        if m: k = m[1] if m[1].isdigit() else str(last) + m[1]; last = m[1] if m[1].isdigit() else last; C.append((k, m[2], m[3], dates(m[2])))
D = []
for n in ranges(a.body):
    k = 0; f = W / f"p-{n:03d}.txt"
    if not f.exists(): print("no page", n); continue
    for l in f.read_text(encoding="utf-8").split("\n"):
        l = l.strip()
        if l.startswith("@new"): k += 1; D.append({"at": f"{n}.{k}", "tags": [], "first": "", "later": ""}); continue
        if not D or not l: continue
        m = re.match(r"@(\w+)\s*(.*)", l)
        if m and m[1] in ("head", "date", "class", "file") and not D[-1]["first"]: D[-1]["tags"].append((m[1], m[2]))
        elif not m and not D[-1]["first"]: D[-1]["first"] = l
        elif m and m[1] == "date": D[-1]["later"] += " " + m[2]                        # a date at the end of the document
parts = []; free = list(C); year = None
for d in D:
    text = " ".join(x for _, x in d["tags"]); T = dates(text) or dates(d["first"]) or dates(d["later"]); hit = [c for c in free if c[3] & T]; c = hit[0] if hit else None
    if c: free.remove(c)
    print(f"\n{d['at']}  " + " / ".join(f"@{t} {x}" for t, x in d["tags"])[:400]); print("      starts: " + d["first"][:110])
    print("      list:   " + (f"{c[0]}. {c[1][:230]} (p. {c[2]})" + (f"   [{len(hit)} entries have this date]" if len(hit) > 1 else "") if c else "NO ENTRY WITH THIS DATE: an enclosure, an annex, a covering note?"))
    y = min(T)[0] if T else year
    if y != year and y: parts.append({"h": f"## {y}"}); year = y
    dt = min(T) if T else None; when = f"{MON[dt[1] - 1]} {dt[2]}, {dt[0]}" if dt else "DATE?"; lead = ". ".join(ordinary(x).strip(" .") for t, x in d["tags"] if t in ("head", "date", "class") and x) + "."
    it = {"h": (f"### Document {c[0]}. " if c else "#### ") + "KIND, FROM to TO, " + when, "at": d["at"], "lead": lead}
    if c:
        s = re.split(r"(?<=[.\"”]) (?=[A-Z(])", c[1]); it["sum"] = c[0]
        if len(s) > 1 and dates(s[-1]): it["cut"] = " " + s[-1]
    parts.append(it)
print("\nentries of the contents list without a document:", "; ".join(f"{k}. {t[:60]}" for k, t, _, _ in free) or "none"); print(len(D), "documents and parts,", len(C), "entries")
if a.skeleton:
    json.dump({"title": "TITLE", "intro": "INTRO", "body": a.body, "contents": a.contents or "", "loose": [], "omit": "[Omission.]", "parts": parts, "notes": {}, "heads": {}, "signs": {}, "fixes": {}, "skip": [], "everywhere": [["(?m)^THE PRESIDENT\\b", "The President"]]}, open(a.skeleton, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("wrote", a.skeleton)
