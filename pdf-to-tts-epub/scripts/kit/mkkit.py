#!/usr/bin/env python3
"""mkkit.py KITS.json OUT_DIR -- packs prepared pages into zips that another agent proofreads on its own computer, away from this workspace

KITS.json: {"about": "what the text is, in a sentence or two", "run": ["rules for the run, one line each"], "leave": "what to leave out",
 "kits": [{"name": "IV.A.1", "ws": "path of a prep_pages.py workspace", "pages": "4-7,10-59", "notes": "what is special in this text, Markdown"}, ...],
 "blind": {"name": "blind check", "seed": 1, "draw": [{"tag": "IVA1", "ws": "...", "pages": "4-7,10-36", "n": 9}, ...]}}
"form": "documents" in KITS.json (for a volume of original documents, one after another) takes START HERE documents.md: tagged pages and a plan of headings.
"pictures": a folder of a kit's own pictures (pNNNa.jpg, pNNNb.jpg) instead of ws/img, for example the enlarged ones that scripts/api/proof_api.py pics makes.
"blind" may be missing. A kit holds the half-page pictures, both machine readings, START HERE.md, an example and check.py; the blind kit holds
pictures only. Kits whose pages are not prepared yet are named and skipped, zips already there are kept. About 0.4 MB a page.
"""
import json, os, random, re, sys, zipfile
K = json.load(open(sys.argv[1], encoding="utf-8")); O = sys.argv[2]; H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(O, exist_ok=True)
def rng(s):
    for part in s.split(","):
        x, _, y = part.partition("-"); yield from range(int(x), int(y or x) + 1)
def fill(t, **d):
    for a, b in d.items(): t = t.replace("{{" + a + "}}", b)
    gone = set(re.findall(r"\{\{[A-Z]+\}\}", t)); assert not gone, gone
    return t
R = lambda f: open(os.path.join(H, f), encoding="utf-8").read()
RUN = "\n".join("- " + x for x in K["run"])
DOC = " documents" if K.get("form") == "documents" else ""
def ready(ws, P, I): return [p for p in P if not all(os.path.exists(f) for f in (f"{I}/p{p:03d}a.jpg", f"{I}/p{p:03d}b.jpg", f"{ws}/draft/p-{p:03d}.txt"))]
def pack(name, put):
    out = f"{O}/{name}.zip"
    if os.path.exists(out): print("there already:", name); return
    with zipfile.ZipFile(out + ".part", "w", zipfile.ZIP_STORED) as z: put(z)
    os.replace(out + ".part", out); print(name, round(os.path.getsize(out) / 1e6, 1), "MB")
for k in K["kits"]:
    P = list(rng(k["pages"])); W = k["ws"]; I = k.get("pictures") or W + "/img"; gone = ready(W, P, I)
    if gone: print("not ready:", k["name"], len(gone), "pages missing, first", gone[0]); continue
    md = fill(R(f"START HERE{DOC}.md"), ABOUT=K["about"], RUN=RUN, LEAVE=K.get("leave", ""), NAME=k["name"], N=str(len(P)), RANGES=k["pages"].replace(",", ", "), NOTES=k["notes"].strip(), FIRST=f"{P[0]:03d}")
    def put(z):
        z.writestr("START HERE.md", md); z.writestr("check.py", R(f"check{DOC}.py").replace("PAGES_HERE", repr(P))); z.writestr("clean/example.txt", R(f"example{DOC}.txt"))
        if DOC: z.writestr("plan/example plan.txt", R("example plan.txt"))
        for p in P:
            for h in "ab": z.write(f"{I}/p{p:03d}{h}.jpg", f"pages/p{p:03d}{h}.jpg")
            z.write(f"{W}/draft/p-{p:03d}.txt", f"draft 1/p-{p:03d}.txt"); z.write(f"{W}/layer/p-{p:03d}.txt", f"draft 2/p-{p:03d}.txt")
    pack(k["name"], put)
B = K.get("blind")
if B:
    r = random.Random(B.get("seed", 1)); D = []
    for d in B["draw"]:                                       # one page from each stretch of equal length, so that the whole text is sampled
        P = [p for p in rng(d["pages"]) if len(open(f"{d['ws']}/draft/p-{p:03d}.txt", encoding="utf-8").read().split()) > 150]; step = len(P) / d["n"]
        D += [(d["tag"], d["ws"], p) for p in sorted({P[int(i * step + r.random() * step)] for i in range(d["n"])})]
    N = [f"{t}-p{p:03d}" for t, _, p in D]
    md = fill(R("BLIND.md"), ABOUT=K["about"], RUN=RUN, LEAVE=K["leave"], N=str(len(N)), LIST=", ".join(N), FIRST=N[0])
    def put(z):
        z.writestr("START HERE.md", md)
        for t, W, p in D:
            for h in "ab": z.write(f"{next(d.get('pictures') or W + '/img' for d in B['draw'] if d['tag'] == t)}/p{p:03d}{h}.jpg", f"pages/{t}-p{p:03d}{h}.jpg")
    pack(B["name"], put); print("drawn:", ", ".join(N))
