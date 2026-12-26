#!/usr/bin/env python3
"""join_pages.py WORKSPACE OUT.md --body 7-86,97-143,149-212 --title "..." [--intro "..."] [--fixes fixes.json] [--log slips.txt]

Joins the proofread pages (WORKSPACE/clean/p-NNN.txt) into one Markdown book:
  << and >> close up paragraphs that run over a page; [[TABLE]] blocks become their [[SUMMARY]]; [[NOTE: ]] becomes [Note: ];
  "> " paragraphs stay as quoted documents; rows of asterisks become ---.
Typist's slips logged by the proofreaders (clean/typos-*.jsonl: page, printed, meant, context) are applied as plainly meant.
A slip that does not land exactly once is listed, not guessed: settle it in fixes.json, {"PAGE": [["from", "to"], ...]},
which also carries any other page-level correction and "skip": [[PAGE, "printed"], ...] for slips to keep as printed.
"""
import argparse, glob, json, re, sys
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("out"); ap.add_argument("--body", required=True); ap.add_argument("--title", required=True); ap.add_argument("--intro", default=""); ap.add_argument("--fixes"); ap.add_argument("--log")
a = ap.parse_args(); W = Path(a.ws) / "clean"; FX = json.load(open(a.fixes, encoding="utf-8")) if a.fixes else {}
SKIP = {(int(p), s) for p, s in FX.get("skip", [])}; slips = {}
for f in sorted(glob.glob(str(W / "typos-*.jsonl"))):
    for l in open(f, encoding="utf-8"):
        if l.strip(): x = json.loads(l); slips.setdefault(int(x["page"]), []).append(x)
done, todo, P, held = [], [], [], []
def ranges(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
for n in ranges(a.body):
    f = W / f"p-{n:03d}.txt"
    if not f.exists(): sys.exit(f"page {n} has no proofread file")
    t = f.read_text(encoding="utf-8").strip()
    for x, y in FX.get(str(n), []):
        if t.count(x) != 1: todo.append(f"page {n}: fixes.json entry found {t.count(x)} times: {x!r}")
        t = t.replace(x, y); done.append((n, x, y))
    for s in slips.get(n, []):
        x, y = s["printed"], s["meant"]
        if (n, x) in SKIP or any(x in u for u, _ in FX.get(str(n), [])): continue
        c = t.count(x)
        if c == 1: t = t.replace(x, y); done.append((n, x, y)); continue
        ctx = s.get("context", ""); i = t.find(ctx[:40]) if c and len(ctx) > 12 else -1; j = t.find(x, i) if i >= 0 else -1
        if 0 <= j < i + len(ctx) + 20:
            t = t[:j] + y + t[j + len(x):]; done.append((n, x, y))
            if x not in y: todo.append(f"page {n}: {x!r} corrected once, still there {c - 1} more time(s): check")
        elif x in t or y not in t: todo.append(f"page {n}: slip found {c} times: {x!r} meant {y!r} | {ctx[:90]}")
    t = re.sub(r"\[\[TABLE\]\].*?\[\[END TABLE\]\]", lambda m: "[Table: " + (re.search(r"\[\[SUMMARY:\s*(.*?)\]\]", m[0], re.S) or ["", "not summarized"])[1].strip() + "]", t, flags=re.S)
    t = re.sub(r"\[\[FIGURE:\s*(.*?)\]\]", r"[Figure: \1]", t, flags=re.S); t = re.sub(r"\[\[NOTE:\s*(.*?)\]\]", r"[Note: \1]", t, flags=re.S)
    for m in re.finditer(r"\[\[\?\s*(.*?)\]\]", t): todo.append(f"page {n}: uncertain word kept: {m[1]!r}")
    t = re.sub(r"\[\[\?\s*(.*?)\]\]", r"\1", t)
    X = [y for y in (z.strip() for z in re.split(r"\n\s*\n", t)) if y]
    for i, x in enumerate(X):
        if i == 0 and x.startswith("<<"):
            x = x[2:].strip(); q = x.startswith(">"); x = x.lstrip("> ").strip()
            if P and P[-1].endswith(">>"):
                if P[-1].startswith("> ") != q: todo.append(f"page {n}: a quoted and a plain paragraph meet at the page break")
                h = P[-1][:-2].rstrip(); P[-1] = h + (" " if not re.search(r"[A-Za-z]-$", h) else "") + x
                if not P[-1].endswith(">>"): P += held; held = []          # the paragraph is complete: now its note
                continue
            todo.append(f"page {n}: starts mid-paragraph but page {n - 1} does not run on")
        m = re.match(r"\[Note: <<\s*(.*)$", x, re.S)
        if m:                                                                 # a note that runs over the page
            L = held if held else P; k = next((k for k in range(len(L) - 1, -1, -1) if L[k].startswith("[Note: ") and L[k].endswith(">>]")), None)
            if k is None: todo.append(f"page {n}: a note goes on but no note ran over")
            else:
                h = L[k][:-3].rstrip(); L[k] = h + (" " if not re.search(r"[A-Za-z]-$", h) else "") + m[1]; continue
        if x.startswith("[Note: ") and P and P[-1].endswith(">>"): held.append(x); continue   # belongs to a paragraph that runs on
        P.append(x)
t = "\n\n".join(P)
for m in re.finditer(r"<<|>>", t): todo.append("left-over join mark: " + t[max(0, m.start() - 50):m.end() + 20])
t = re.sub(r"(?m)^(?:> )?\*(?: ?\*)+$", "---", t); t = re.sub(r"(?m)^(#+ .*[a-z])\.$", r"\1", t)
Path(a.out).write_text(f"# {a.title}\n\n" + (f"*{a.intro}*\n\n" if a.intro else "") + t.strip() + "\n", encoding="utf-8")
if a.log: Path(a.log).write_text("\n".join(f"p. {n}: {x!r} -> {y!r}" for n, x, y in done) + "\n", encoding="utf-8")
print(f"{len(t.split())} words, {len(P)} paragraphs, {len(done)} slips corrected"); print("\n".join("TO SETTLE  " + x for x in todo) or "nothing left to settle")
