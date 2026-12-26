#!/usr/bin/env python3
"""indent.py BOOK.md WORKSPACE OUT.md FIRST LAST -> marks with "> " every paragraph that is set in from the left margin on its page

For a book made without the proofread route: quoted documents then show as quotations in the EPUB, and the narrator takes a breath
where one starts or ends. FIRST and LAST are the PDF pages the text comes from; WORKSPACE holds tsv/p-NNN.tsv (300 dpi). It prints
how many paragraphs were set in; the measured offsets go to indent.json beside OUT.md: normal text stays under about 50 pixels and quotations start
at about 70, so look at anything between.
"""
import csv,re,sys,glob,statistics as st,collections
from difflib import SequenceMatcher
N=lambda w:re.sub(r"[^a-z0-9]","",w.lower())
f,ws,out=sys.argv[1:4]; t=open(f,encoding="utf-8").read()
P=t.split("\n\n"); MG={}; PG=[]; W=[]           # words of the pages, in order: (word, left of its line, page margin, line id)
A,B_=int(sys.argv[4]),int(sys.argv[5])
for g in sorted(glob.glob(ws+"/tsv/*.tsv")):
    if not A<=int(g[-7:-4])<=B_: continue
    R=[r for r in csv.DictReader(open(g,encoding="utf-8"),delimiter="\t",quoting=csv.QUOTE_NONE) if N(r["text"] or "")]
    L=collections.OrderedDict()
    for r in R: L.setdefault((r["block_num"],r["par_num"],r["line_num"]),[]).append(r)
    left={k:min(int(x["left"]) for x in v) for k,v in L.items()}
    long=[left[k] for k,v in L.items() if len(v)>=6]
    if not long: continue
    # slope of the page: the left edge drifts down the page; the margin is the lowest common left edge
    m=sorted(long)[max(0,len(long)//10)]
    MG[int(g[-7:-4])]=m; PG.append((int(g[-7:-4]),L,left))
for k0,L,left in PG:
    near=st.median([v for k,v in MG.items() if abs(k-k0)<=9 and v<=min(MG[x] for x in MG if abs(x-k0)<=9)+60]); m=min(MG[k0],near+25)
    for k,v in L.items():
        for i,r in enumerate(v): W.append((N(r["text"]),left[k]-m,k0,(k0,)+k,len(v)))
words=[w[0] for w in W]; pos=0; res=[]; book=[]
for i,p in enumerate(P):
    q=[N(x) for x in p.split() if N(x)]
    if p.startswith("#") or not q: res.append(None); continue
    win=words[max(0,pos-150):pos+len(q)*2+900]; sm=SequenceMatcher(None,q,win,autojunk=False)
    B=[b for b in sm.get_matching_blocks() if b.size>=(3 if len(q)>5 else 1)]
    if not B or sum(b.size for b in B)<.5*len(q): res.append(("?",0)); continue
    base=max(0,pos-150); lines=collections.OrderedDict()
    for b in B:
        for k in range(b.size): x=W[base+b.b+k]; lines[x[3]]=(x[1],x[4])
    pos=base+B[-1].b+B[-1].size; L=list(lines.values()); body=[a for a,n in L[1:]] or [a for a,n in L]
    res.append((st.median(body),len(L)))
n=0; q=False
for i,(p,r) in enumerate(zip(P,res)):
    if r is None: q=False; continue
    if r[0]=="?": q=False; continue
    q=r[0]>60 and (r[1]>1 or (re.match(r"\(?[a-zA-Z0-9]{1,2}[.)] ",p) is not None and r[0]>60))
    if q: P[i]="> "+p; n+=1
open(out,"w",encoding="utf-8").write("\n\n".join(P)); print(n,"paragraphs set in;",sum(1 for r in res if r and r[0]=="?"),"not placed")
import json; import os; json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(out)),"indent.json"),"w"))
