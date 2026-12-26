import re, sys, glob
ws = sys.argv[1]; prev = None; marks = {}; defs = {}
for f in sorted(glob.glob(ws + "/clean/p-*.txt")):
    p = int(f[-7:-4]); t = open(f, encoding="utf-8").read().strip()
    m = re.search(r"\[\[NOTE ", t); body = (t[:m.start()] if m else t).strip(); notes = t[m.start():] if m else ""
    for x in re.findall(r"\{\{(.*?)\}\}", body): marks.setdefault(x, []).append(p)
    for x in re.findall(r"\[\[(?:END )?NOTE [^\]]*\]\]", notes): defs.setdefault(x, []).append(p)
    ps = [x.strip() for x in re.split(r"\n\s*\n", body) if x.strip()]
    st = bool(ps) and ps[0].startswith("<<"); en = bool(ps) and ps[-1].endswith(">>")
    for i, x in enumerate(ps):
        if "<<" in x and i: print("stray << in", p, x[:60])
        if ">>" in x and i < len(ps) - 1: print("stray >> in", p, x[-60:])
        if "\n" in x: print("line break inside a paragraph", p, x[:70])
        if x.startswith("> ") and i == 0: pass
    if prev and prev[0] == p - 1 and prev[1] != st: print("JOIN mismatch", p - 1, p, "| end:", prev[2][-60:], "| start:", ps[0][:60] if ps else "")
    prev = (p, en, ps[-1] if ps else "")
print("marks", marks); print("defs", defs)
