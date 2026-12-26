"""jc.py VOL ... : is every word of the pages in the book, once? Tables, footnotes and headings that were changed on purpose are left out of the comparison"""
import sys,re,io,contextlib,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: cfg.py, titles.py, books.py, decide.py
from arch import *; from cfg import CFG; from fin import book; from joincheck import check
for v in sys.argv[1:]:
    with contextlib.redirect_stdout(io.StringIO()): P,B,N,log,left=book(v)
    Q={}; notes=False
    for p,t in P.items():
        t=re.sub(r"\[\[TABLE\]?\]?.*?\[\[END TABLE\]\]"," ",t,flags=re.S); t=re.sub(r"\[\[FIGURE:.*?\]\]"," ",t,flags=re.S); t=re.sub(r"\[\[NOTE:? ?.*?\]\]"," ",t,flags=re.S); out=[]
        for b in re.split(r"\n\s*\n",t):
            b=b.strip()
            if re.match(r"#+ ",b): notes=bool(re.search("FOOTNOTES",b.upper()))
            if notes or not b: continue
            out.append(re.sub(r"\{\w+\}|\[\[\?|\]\]|¤"," ",b))
        t="\n\n".join(out); t=re.sub(r"([A-Za-z]{2,})-\s*>>",r"\1->>",t); Q[p]=t
    K=list(Q)                                           # words divided by the page break
    for a,b in zip(K,K[1:]):
        m=re.search(r"([A-Za-z]{2,})->>\s*$",Q[a]); n=re.match(r"\s*<<([A-Za-z]+)",Q[b])
        if m and n: Q[a]=re.sub(r"([A-Za-z]{2,})->>\s*$",lambda x:x[1]+n[1],Q[a]); Q[b]=re.sub(r"^\s*<<[A-Za-z]+","",Q[b])
    s="\n\n".join(b for p,b in B if not re.match(r"\[(Table|Figure|Note)",b)); print("==",v)
    R=check(Q,s,0)
    for p,l,r in R:
        if re.sub(r"\W","",l)==re.sub(r"\W","",r): continue
        if len(l.split())+len(r.split())<=2 and not (l and r) and len(l+r)<4: continue
        if re.fullmatch(r"(?:\d{1,2} )?(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec|\d\d| )+(?: \d\d)?",l) : continue
        print(f"  p{p} - {l[:160]} | + {r[:160]}")
