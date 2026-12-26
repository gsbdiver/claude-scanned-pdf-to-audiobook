#!/usr/bin/env python3
"""onesided.py WORKSPACE PAGES -- places where at least one machine reading has a different REAL word than the proofread page.
check_pages.py only lists places where both machines agree against the proofreader; a small word read wrong (of/or, on/in, the/this)
can hide where the machines differ from each other. Prints page, context, proofread word(s), the readings."""
import csv,difflib,re,sys
from lexicon import known
ws=sys.argv[1]
def rng(s):
    for part in s.split(","):
        x,_,y=part.partition("-"); yield from range(int(x),int(y or x)+1)
tok=lambda t:re.findall(r"[a-z0-9]+",re.sub(r"(?<=[a-z])['’](?=[a-z])","",re.sub(r"(\w)-\s*\n\s*(\w)",r"\1\2",t.lower())))
def tsv(p):
    L={}
    for r in csv.DictReader(open(f"{ws}/tsv/p-{p:03d}.tsv",encoding="utf-8"),delimiter="\t",quoting=csv.QUOTE_NONE):
        if (r["text"] or "").strip(): L.setdefault((int(r["block_num"]),int(r["par_num"]),int(r["line_num"])),[]).append(r["text"])
    return "\n".join(" ".join(v) for v in L.values())
def diffs(m,c):
    s=difflib.SequenceMatcher(None,m,c,autojunk=False); out={}
    for op,a,b,x,y in s.get_opcodes():
        if op=="equal": continue
        out[(x,y)]=(op," ".join(m[a:b]))
    return out
n=0
for p in rng(sys.argv[2]):
    c=tok(re.sub(r"\[\[.*?\]\]|<<|>>|\* \* \*","",open(f"{ws}/clean/p-{p:03d}.txt",encoding="utf-8").read()))
    R=[diffs(tok(tsv(p)),c),diffs(tok(open(f"{ws}/layer/p-{p:03d}.txt",encoding="utf-8",errors="ignore").read()),c)]
    seen=set()
    for k in sorted(set(R[0])|set(R[1])):
        for i,d in enumerate(R):
            if k not in d or (k,d[k]) in seen: continue
            op,w=d[k]; x,y=k; mine=" ".join(c[x:y]); W=w.split()
            if len(W)>3 or y-x>3: continue
            if op=="insert" and y-x<=2 and mine:              # the machine lost my word: only worth a look for small words
                continue
            if op=="delete" and not all(known(q) and (len(q)>1 or q in "ai") for q in W): continue
            if op=="replace" and not (all(known(q) and (len(q)>1 or q in "ai") for q in W) and "".join(W)!="".join(c[x:y])): continue
            seen.add((k,d[k])); n+=1
            print(f"p{p} | {' '.join(c[max(0,x-4):x])} [{mine}] {' '.join(c[y:y+4])} | {'TL'[i]}: {w or '-'}")
print(n)
