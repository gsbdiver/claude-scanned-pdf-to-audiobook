"""python3 check.py -- run beside the folders clean, "draft 1" and "draft 2". Lists missing pages, page joins whose marks do not match, and words that the
proofread page has differently although both machine readings agree with each other."""
import difflib, os, re
P = PAGES_HERE
read = lambda d, p: open(f"{d}/p-{p:03d}.txt", encoding="utf-8", errors="ignore").read()
def words(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    t = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t)
    return re.findall(r"[a-z0-9]+(?:[.,'][a-z0-9]+)*", re.sub(r"\[\[(?:[A-Z ]+:?|\?)?|\]\]|\{\d+\w?\}|<<|>>", " ", t).lower())
missing = [p for p in P if not os.path.exists(f"clean/p-{p:03d}.txt")]
print("pages without a file:", missing or "none"); n = 0
C = {p: read("clean", p).strip() for p in P if p not in missing}
for a, b in zip(P, P[1:]):
    if b == a + 1 and a in C and b in C and C[a].endswith(">>") != C[b].startswith("<<"): print(f"join between {a} and {b}: only one side has its mark")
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
