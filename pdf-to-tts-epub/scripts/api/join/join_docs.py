#!/usr/bin/env python3
"""join_docs.py WORKSPACE BOOK.json OUT.md [--clean clean] [--log-dir DIR]

Joins the proofread pages of a volume of original documents (pages in the tagged format of proofreader-brief-documents.md) into one
Markdown book. The typed text is taken from the pages; the order, headings, summaries and opening lines come from BOOK.json, written by
whoever makes the volume:
  title, intro
  contents   pages of the study's contents list; its entries ("12. ...", "9a. ...") become the summaries under the headings
  parts      list of {"h": "## 1940"}  or  {"at": "13.1", "h": "### Document 1. ...", "sum": "1", "lead": "..."}
             at = PAGE.K, the K-th @new on that page (PAGE.0 = what stands before the first @new); a list of them is joined; none = heading only
             sum = number of the contents entry; "cut" = the end of that entry to leave off (who, to whom, date: the heading has it)
             lead = the document's own heading in one spoken line; before = a bracketed remark put in front; quote = true sets it as "> "
  notes      {"17.51": "keep" | "drop" | "lead" | "text to use instead"}: every foot note must be decided; citations only are dropped
  heads      {"26": {"SECTION II": "Section II."}}: heading lines inside a document, as they should read
  signs      {"63": "Edward R. Stettinius, Jr."}: signature lines that need more than closing up the brackets
  fixes      {"25": [["from", "to"]]}, skip: [[PAGE, "printed"]] for slips to keep as printed
Writes beside OUT.md (or in --log-dir): "typing slips corrected.txt", "left out.txt" (every tagged line and note not in the book) and prints
what is still to settle, among it every word of a heading or opening line that is not on the document's own page or in the contents list.
"""
import argparse, glob, json, re
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("ws"); ap.add_argument("book"); ap.add_argument("out"); ap.add_argument("--clean", default="clean"); ap.add_argument("--log-dir"); ap.add_argument("--marks", action="store_true"); a = ap.parse_args()
W = Path(a.ws) / a.clean; B = json.load(open(a.book, encoding="utf-8")); D = Path(a.log_dir or Path(a.out).parent); todo, done, out_ = [], [], []
def ranges(s):
    for part in str(s).split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
SKIP = {(int(p), s) for p, s in B.get("skip", [])}; slips = {}; FX = B.get("fixes", {})
for f in sorted(glob.glob(str(W / "typos-*.jsonl"))):
    for l in open(f, encoding="utf-8"):
        if l.strip(): x = json.loads(l); slips.setdefault(int(x["page"]), []).append(x)
def page(n):
    t = (W / f"p-{n:03d}.txt").read_text(encoding="utf-8").strip()
    for x, y in FX.get(str(n), []):
        if t.count(x) != 1: todo.append(f"page {n}: fix found {t.count(x)} times: {x!r}")
        else: done.append((n, x, y))
        t = t.replace(x, y)
    for s in slips.get(n, []):
        x, y = s["printed"], s["meant"]
        if (n, x) in SKIP: continue
        ctx = s.get("context", ""); i = t.find(ctx) if ctx else -1; j = t.find(x, i) if i >= 0 else -1; L = r"(?<![A-Za-z])" + re.escape(x) + r"(?![A-Za-z])"
        m = re.search(L, t[i:i + len(ctx) + 5]) if i >= 0 else None
        if m: t = t[:i + m.start()] + y + t[i + m.end():]; done.append((n, x, y))
        elif len(re.findall(L, t)) == 1: t = re.sub(L, lambda _: y, t); done.append((n, x, y))
        else: todo.append(f"page {n}: slip not placed: {x!r} meant {y!r} | {ctx[:80]}")
    return t
# --- cut the pages into documents
CH, order, cur = {}, [], None; body = [p for p in ranges(B["body"])]
for n in body:
    k = 0; t = page(n); first = True
    for l in (x.strip() for x in t.split("\n")):
        if not l: continue
        if l.startswith("@new"):
            k += 1; cur = f"{n}.{k}"; CH[cur] = []; order.append(cur); first = False; continue
        if first and k == 0 and (cur is None or (n in B.get("loose", []) )): cur = f"{n}.0"; CH[cur] = []; order.append(cur)
        first = False; CH[cur].append((n, l))
# --- the contents list
C = {}; last = None; CT = B.get("ct","")
for n in ranges(B["contents"]) if B.get("contents") else []:
    for l in page(n).split("\n"):
        m = re.match(r"(\d+|[a-z])\. (.*?)(?: \| page (\S+))?$", l.strip())
        if m: key = m[1] if m[1].isdigit() else last + m[1]; last = m[1] if m[1].isdigit() else last; C[key] = m[2]; CT += " " + l
used = set(); usedc = set(); T = [f"# {B['title']}", f"*{B['intro']}*"]
def sign(n, s):
    s = re.sub(r"^handwritten:\s*|^/s/\s*", "", s); s = re.sub(r"\[([^\]]*)\]", r"\1", s) if not s.startswith("[") else s
    return s.title().replace("Mcc", "McC") if s.isupper() and len(s) > 3 else s
WD = lambda s: re.findall(r"[a-z0-9]+", s.lower().replace("é", "e").replace("ç", "c").replace("'", ""))
SMALL = set("p m am pm sections section attachment signed forwarded same paragraphs paragraph greenwich secretaries according group international affairs territory hawaii geneva canberra embassy delegation niact eyes only under acting washington london united nations new york mission joint chiefs staff president special committee assistant department defense minutes extracts paper report estimate annex tab paris saigon hanoi nanking chungking london moscow bangkok washington potsdam american embassy embassies consul consulate consulates general secretary ambassador diplomatic consular officers officer outgoing incoming airgram circular number no urgent state department legation missions copy text undated enclosure enclosures appendix first second third fourth fifth sixth fragment printed typed handwritten end another paper before after acting policy statement cover despatch dated sent addressed new delhi draft document the a an of to from by in at on and with for no part one two three seven telegram letter memorandum memoranda message extract conversation note covering enclosure annex despatch summary received subject participants date addressed january february march april may june july august september october november december".split())
def emit(item):
    ks = item.get("at"); ks = [ks] if isinstance(ks, str) else ks or []
    if item.get("h"): T.append(item["h"])
    S = None
    if "sumtext" in item:
        usedc.add(item["sum"]); out_.append((B["contents"], "contents entry " + item["sum"] + ", source line", item.get("cut", "")))
        if item["sumtext"]: T.append(f"*Summary: {item['sumtext']}*")
    elif item.get("sum"):
        S = C.get(item["sum"]); usedc.add(item["sum"])
        if S is None: todo.append(f"no contents entry {item['sum']}"); S = ""
        cut = item.get("cut", "")
        if cut and cut not in S: todo.append(f"contents entry {item['sum']}: cut not found: {cut!r}")
        out_.append((B["contents"], "contents entry " + item["sum"], cut)); S = S.replace(cut, "").strip(); S += "" if re.search(r"[.?!)\"]$", S) else "."
        T.append(f"*Summary: {S}*")
    if item.get("before"): T.append(item["before"])
    if item.get("lead"): T.append(item["lead"])
    have = WD(CT) + [w for k in ks for n, l in CH[k] for w in WD(l)] + WD(item.get("also", "")); miss = [w for w in WD((item.get("h") or "") + " " + (item.get("lead") or "")) if w not in have and w not in SMALL and not re.fullmatch(r"\d+[a-z]", w)]
    if miss: todo.append(f"{item.get('h', ks)}: not on the page: {' '.join(miss)}")
    heads = []; start = len(T) - sum(bool(item.get(q)) for q in ("h", "sum", "before", "lead"))
    for k in ks:
        used.add(k); hold = []; opened = False
        for n, l in CH[k]:
            m = re.match(r"@(\w+)\s*(.*)", l)
            if m:
                t, x = m[1], m[2].strip()
                if t == "note":
                    num, _, txt = x.partition("|"); num = num.strip(); txt = txt.strip(); key = f"{n}.{num.split()[0]}"; d = B["notes"].get(key)
                    if "continued" in num:
                        if hold and hold[-1][0]: hold[-1] = (True, hold[-1][1][:-1] + " " + txt + "]")
                        elif T[-1].startswith("[Note:"): T[-1] = T[-1][:-1] + " " + txt + "]"
                        else: todo.append(f"page {n}: note {num} has nothing to continue")
                        continue
                    if d is None: todo.append(f"page {n}: note {num} not decided: {txt[:110]}"); continue
                    if d in ("drop", "lead"): out_.append((n, "note " + num + (" (used in the opening line)" if d == "lead" else ""), txt)); continue
                    txt = txt if d == "keep" else d
                    if d != "keep": out_.append((n, "note " + num + " as printed (shortened or led in by the word it hangs on)", _ and x.partition("|")[2].strip()))
                    if txt == "-": continue
                    q = f"[Note: {txt}]"
                    if T[-1].endswith(">>"): hold.append((True, q))
                    else: T.append(q)
                elif t == "omit": T.append(B.get("omit", "[Omission.]"))
                elif t == "sub": T.append("#### " + x.rstrip(".")); opened = True
                elif t == "line": T.append(x if re.search(r"[.?!:;\")\]]$", x) else x + "."); opened = True
                elif t == "sign":
                    s = B.get("signs", {}).get(f"{n}", None) if not isinstance(B.get("signs", {}).get(f"{n}"), dict) else B["signs"][f"{n}"].get(x)
                    if s == "-": out_.append((n, "@sign", x)); continue
                    if s and s != x: out_.append((n, "@sign as printed", x))
                    if T[-1].endswith(">>"): out_.append((n, "@sign at the end of a section, the text goes on", x)); continue
                    T.append(s or sign(n, x))
                elif t in ("head", "date", "class") and x in B.get("heads", {}).get(str(n), {}):
                    y = B["heads"][str(n)][x]
                    if y and y != "-": T.append(y)
                    elif y == "-": out_.append((n, "@" + t, x))
                elif t in ("head", "date") and opened: todo.append(f"page {n}: heading line inside the document, not in 'heads': {x}")
                elif t == "num":
                    out_.append((n, "@num (telegram number, in the heading)", x))
                    if x.strip(". ").lower() not in ((item.get("h") or "") + (item.get("lead") or "")).lower(): todo.append(f"page {n}: telegram number {x} is not in heading or opening line of {item.get('h')}")
                elif t in ("head", "date", "class"): heads.append((n, t, x))
                else: out_.append((n, "@" + t, x))
                continue
            opened = True; q = l.startswith("> ") or bool(item.get("quote")); x = l[2:].strip() if l.startswith("> ") else l
            if x.startswith("<<"):
                x = x[2:].strip()
                if T[-1].endswith(">>"):
                    h = T[-1][:-2].rstrip(); cutw = re.search(r"[A-Za-z]+-$", h)
                    if cutw: print("word divided by the page break:", cutw[0] + " " + x.split()[0]); T[-1] = h[:-1] + x
                    else: T[-1] = h + (f" «{n}» " if a.marks else " ") + x
                    if not T[-1].endswith(">>"): T.extend(y for _, y in hold); hold = []
                    continue
                todo.append(f"page {n}: starts in mid-paragraph, but the page before does not run on")
            T.append((f"«{n}» " if a.marks else "") + ("> " if q else "") + x)
        if hold: todo.append(f"{k}: notes left hanging: {hold}")
    text = set(WD(" ".join(T[start:])))
    for n, t, x in heads:
        w = [y for y in WD(x) if y not in text and y not in ("stamped", "recd", "date")]
        if w: out_.append((n, f"@{t} (not in the book: {' '.join(w)})", x))
for item in B["parts"]: emit(item)
for k in order:
    if k not in used: todo.append(f"document at {k} is not in the book: {' / '.join(l for _, l in CH[k][:3])[:120]}")
for k in C:
    if k not in usedc: todo.append(f"contents entry {k} not used: {C[k][:80]}")
t = "\n\n".join(T)
for m in re.finditer(r"\[\[.*?\]\]", t): todo.append("still doubtful: " + t[max(0, m.start() - 40):m.end() + 20].replace("\n", " "))
t = re.sub(r"\[\[\?\s*(.*?)\]\]", r"\1", t)
for x, y in B.get("everywhere", []):
    n = len(re.findall(x, t)); t = re.sub(x, y, t)
for m in re.finditer(r"<<|>>", t): todo.append("left-over join mark: " + t[max(0, m.start() - 50):m.end() + 20])
Path(a.out).write_text(t.strip() + "\n", encoding="utf-8")
(D / "typing slips corrected.txt").write_text("\n".join(f"p. {n}: {x!r} -> {y!r}" for n, x, y in sorted(done, key=lambda z: z[0])) + "\n", encoding="utf-8")
(D / "left out.txt").write_text("What stands on the pages and is not in the book, or stands there in another form. p. = page of the scan.\n\n" + "\n".join(f"p. {n}: {w}: {x}" for n, w, x in sorted(out_, key=lambda z: (int((re.match(r"\d+",str(z[0])) or [0])[0]))) if x) + "\n", encoding="utf-8")
print(f"{len(t.split())} words, {len(CH)} documents and parts, {len(done)} slips corrected, {len(out_)} lines in 'left out.txt'"); print("\n".join("TO SETTLE  " + x for x in todo) or "nothing left to settle")
