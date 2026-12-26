#!/usr/bin/env python3
"""join_notes.py WORKSPACE OUT.md --body 7-73,75-83 --title "..." [--intro "..."] [--fixes fixes.json] [--log slips.txt] [--heads heads.json] [--after after.json]

join_pages.py for a report with numbered footnotes of substance. The proofreaders leave {{4}} where the mark stands and write the
note at the foot of the page file between [[NOTE 4]] and [[END NOTE 4]] ([[NOTE 4 RUNS ON]] / [[NOTE 4 CONTINUED]] over a page break).
Here each note moves to the end of the paragraph that carries its mark, so the listener hears it where it belongs:
  prose notes of any length become one [Note: ...] paragraph;
  notes with a list keep the list, set apart ("> "), between "[Note:] ..." and "[End of note.]" ([Note:] and not [Note: ...], because say.py
  says "End of note." after every paragraph that is all [Note: ...])
--after: {"5": "last words of another paragraph"} puts a note after that paragraph instead (a mark in front of a list, say).
--heads: [["#### February 1965", "### February 1965 to June 1965"], ...] puts a heading of the contents page before a heading of the text
  (or before the paragraph that begins with the words given).
Slips and fixes work as in join_pages.py. Asterisk notes are keyed by page: "*19".
"""
import argparse, glob, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lexicon import known
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("out"); ap.add_argument("--body", required=True); ap.add_argument("--title", required=True); ap.add_argument("--intro", default="")
ap.add_argument("--fixes"); ap.add_argument("--log"); ap.add_argument("--heads"); ap.add_argument("--after")
a = ap.parse_args(); W = Path(a.ws) / "clean"; J = lambda f, d: json.load(open(f, encoding="utf-8")) if f else d
FX, HEADS, AFTER = J(a.fixes, {}), J(a.heads, []), J(a.after, {}); SKIP = {(int(p), s) for p, s in FX.get("skip", [])}; slips = {}
for f in sorted(glob.glob(str(W / "typos-*.jsonl"))):
    for l in open(f, encoding="utf-8"):
        if l.strip(): x = json.loads(l); slips.setdefault(int(x["page"]), []).append(x)
done, todo, P, N, order = [], [], [], {}, []
def ranges(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
def add(L, x, n, what):
    """append paragraph x to list L, closing up a paragraph that runs over the page"""
    if x.startswith("<<"):
        x = x[2:].strip(); x = re.sub(r"^> ", "", x)
        if L and L[-1].endswith(">>"):
            h = L[-1][:-2].rstrip(); m = re.search(r"([A-Za-z]+)-$", h)
            if m:       # a word cut by the page break: "circu-" + "lating" loses its hyphen, "cease-" + "fire" keeps it
                w = re.match(r"[A-Za-z]*", x)[0]; whole = known(m[1] + w) and not (known(m[1]) and known(w) and len(m[1]) > 2 and len(w) > 2)
                L[-1] = (h[:-1] if whole else h) + x; todo.append(f"page {n}: word over the page break: {(m[1] + w) if whole else m[1] + '-' + w}")
            else: L[-1] = h + " " + x
            return
        todo.append(f"page {n}: {what} starts mid-paragraph but nothing runs on to it")
    elif L and L[-1].endswith(">>"): todo.append(f"page {n}: {what} before it runs on, but this one does not go on from it"); L[-1] = L[-1][:-2].rstrip()
    L.append(x)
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
        if 0 <= j < i + len(ctx) + 20: t = t[:j] + y + t[j + len(x):]; done.append((n, x, y)); todo.append(f"page {n}: {x!r} corrected once, still there {c - 1} more time(s): check") if x not in y else None
        elif x in t or y not in t: todo.append(f"page {n}: slip found {c} times: {x!r} meant {y!r} | {ctx[:90]}")
    for m in re.finditer(r"\[\[\?\s*(.*?)\]\]", t): todo.append(f"page {n}: uncertain word kept: {m[1]!r}")
    t = re.sub(r"\[\[\?\s*(.*?)\]\]", r"\1", t); t = t.replace("{{*}}", "{{*%d}}" % n)
    t = re.sub(r"\[\[TABLE\]\].*?\[\[END TABLE\]\]", lambda m: "[Table: " + (re.search(r"\[\[SUMMARY:\s*(.*?)\]\]", m[0], re.S) or ["", "not summarized"])[1].strip() + "]", t, flags=re.S)
    t = re.sub(r"\[\[FIGURE:\s*(.*?)\]\]", r"[Figure: \1]", t, flags=re.S)
    cur = None
    for x in (z.strip() for z in re.split(r"\n\s*\n", t)):
        if not x: continue
        m = re.fullmatch(r"\[\[(END )?NOTE (\S+?)(?: (RUNS ON|CONTINUED))?\]\]", x)
        if m:
            k = m[2] + (str(n) if m[2] == "*" else "")
            if m[1] or m[3] == "RUNS ON":
                if cur != k: todo.append(f"page {n}: note {k} closed but {cur} was open")
                cur = None
            else:
                cur = k
                if (k in N) != (m[3] == "CONTINUED"): todo.append(f"page {n}: note {k} opened twice or never begun")
                if k not in N: N[k] = []; order.append(k)
            continue
        if cur is None: add(P, x, n, "the text")
        else: add(N[cur], x, n, "note " + cur)
    if cur: todo.append(f"page {n}: note {cur} never closed")
LIST = re.compile(r"(?:-- |\d{1,2}[.)] |\([a-z0-9]\) |[a-z][.)] )")
def block(k):
    L = N[k]; i = next((i for i, x in enumerate(L) if LIST.match(x)), None)
    if i is None: return ["[Note: " + " ".join(L) + "]"]
    j = max(q for q, x in enumerate(L) if LIST.match(x))
    return ["[Note:] " + " ".join(L[:i])] + ["> " + x for x in L[i:j + 1]] + [" ".join(L[j + 1:] + ["[End of note.]"])]
out, wait, used = [], {}, set()
for x in P:
    ks = re.findall(r"\{\{(.*?)\}\}", x); x = re.sub(r"\{\{.*?\}\}", "", x)
    for h, new in HEADS:
        if x == h or (not h.startswith("#") and x.startswith(h)): out.append(new)
    out.append(x)
    for k in ks:
        if k not in N: todo.append(f"mark {k} has no note"); continue
        if k in AFTER: wait[k] = AFTER[k]
        else: out += block(k); used.add(k)
    for k, w in list(wait.items()):
        if x.endswith(w): out += block(k); used.add(k); del wait[k]
for k in order:
    if k not in used: todo.append(f"note {k} was not placed")
t = "\n\n".join(out)
for m in re.finditer(r"<<|>>|\{\{|\[\[", t): todo.append("left-over mark: " + t[max(0, m.start() - 50):m.end() + 20])
t = re.sub(r"(?m)^(?:> )?\*(?: ?\*)+$", "---", t)
Path(a.out).write_text(f"# {a.title}\n\n" + (f"*{a.intro}*\n\n" if a.intro else "") + t.strip() + "\n", encoding="utf-8")
if a.log: Path(a.log).write_text("\n".join(f"p. {n}: {x!r} -> {y!r}" for n, x, y in done) + "\n", encoding="utf-8")
print(f"{len(t.split())} words, {len(out)} paragraphs, {len(done)} slips corrected, {len(used)} notes placed"); print("\n".join("TO SETTLE  " + x for x in todo) or "nothing left to settle")
