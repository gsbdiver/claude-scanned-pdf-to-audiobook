"""python3 check.py -- run beside the folders clean, plan, "draft 1" and "draft 2". Lists missing pages, page joins whose marks do not match, every @new and
footnote without its block or decision in the plan, and words that the page file has differently although both machine readings agree with each other."""
import difflib, glob, os, re
P = PAGES_HERE
read = lambda d, p: open(f"{d}/p-{p:03d}.txt", encoding="utf-8", errors="ignore").read()
def words(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    t = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t)
    return re.findall(r"[a-z0-9]+(?:[.,'][a-z0-9]+)*", re.sub(r"(?m)^@\w+|\[\[(?:unreadable)?:?\??|\]\]|<<|>>", " ", t).lower())
missing = [p for p in P if not os.path.exists(f"clean/p-{p:03d}.txt")]
print("pages without a file:", missing or "none"); n = 0
C = {p: read("clean", p).strip() for p in P if p not in missing}
body = lambda t: [l.strip() for l in t.split("\n") if l.strip() and not l.startswith("@")]
for a, b in zip(P, P[1:]):
    if b == a + 1 and a in C and b in C and body(C[a]) and body(C[b]) and body(C[a])[-1].endswith(">>") != body(C[b])[0].startswith("<<"): print(f"join between {a} and {b}: only one side has its mark")
TAGS = "new num class head date route sub line sign note omit table hand left".split(); news, notes = [], []
for p, t in C.items():
    k = 0
    for l in t.split("\n"):
        m = re.match(r"@(\w+)", l)
        if m and m[1] not in TAGS: print(f"page {p}: unknown tag @{m[1]}")
        if l.startswith("@new"): k += 1; news.append(f"{p}.{k}")
        m = re.match(r"@note\s+([^|]+?)\s*\|", l)
        if m and "continued" not in m[1]: notes.append(f"{p}.{m[1].split()[0]}")
        if l.startswith("@note") and "|" not in l: print(f"page {p}: a footnote without its number and |: {l[:60]}")
at, dec, heads = [], set(), 0
for f in sorted(glob.glob("plan/plan-*.txt")):
    for i, l in enumerate(open(f, encoding="utf-8"), 1):
        l = l.strip()
        if not l: continue
        k, _, v = l.partition(" "); v = v.strip()
        if k == "at": at.append(v)
        elif k == "h":
            heads += 1
            if not re.match(r"####? \S", v): print(f"{f} line {i}: a heading begins with ### or ####: {v[:60]}")
        elif k == "note": dec.add(v.partition("|")[0].strip())
        elif k == "lead":
            if v != "-" and not re.search(r"[.?!\")\]]$", v): print(f"{f} line {i}: the opening line does not end in a full stop")
        elif k == "inside":
            if v.count("|") < 2: print(f"{f} line {i}: inside needs PAGE | printed line | text")
        elif k not in ("before", "remark"): print(f"{f} line {i}: does not begin with at, h, lead, before, note, inside or remark: {l[:70]}")
for x in news:
    if x not in at: print("no block in the plan for the document that starts at", x)
for x in at:
    if x not in news: print("block at", x, "but there is no such @new on that page")
    if at.count(x) > 1: print("two blocks at", x)
for x in notes:
    if x not in dec: print("footnote", x, "has no decision in the plan")
for x in sorted(dec):
    if x not in notes: print("decision for footnote", x, "but there is no such @note on the page")
print(len(news), "@new,", len(at), "blocks,", heads, "headings,", len(notes), "footnotes")
for p in C:
    c = words(C[p]); D = []
    for d in ("draft 1", "draft 2"):
        m = words(read(d, p)); s = {}
        for op, i, j, x, y in difflib.SequenceMatcher(None, c, m, autojunk=False).get_opcodes():
            if op == "replace" and j - i <= 3 and y - x <= 3: s[(i, j)] = " ".join(m[x:y])
        D.append(s)
    for k in sorted(set(D[0]) & set(D[1])):
        if D[0][k] == D[1][k] and "".join(c[k[0]:k[1]]) != D[0][k].replace(" ", ""):
            n += 1; print(f"page {p}: ... {' '.join(c[max(0,k[0]-4):k[0]])} [{' '.join(c[k[0]:k[1]])}] {' '.join(c[k[1]:k[1]+3])} ... both machines: {D[0][k]}")
print(n, "words to look at again")
