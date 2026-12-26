"""every untagged paragraph of the pages must be in the book, once, in order; list what is not"""
import sys,re,json,os
from pathlib import Path
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: books.py, decide.py
from books import CFGV; ID={v:c["id"] for v,c in CFGV.items()}
N=lambda s:re.sub(r"[^a-z0-9$%]+"," ",re.sub(r"\{[^}]*\}","",re.sub(r"\[\[\??|\]\]","",s)).lower()).split()
for v in sys.argv[1:]:
    b=Path(f"out/{ID[v]}/book.md").read_text(encoding="utf-8"); B=N(b); S={}
    for i in range(len(B)-4): S.setdefault(tuple(B[i:i+5]),[]).append(i)
    tot=mis=0; print("=====",v,len(B))
    for f in sorted(Path(f"ws/{v}/clean").glob("p-*.txt")):
        t=f.read_text(encoding="utf-8"); q=[]
        for l in t.split("\n"):
            if not l.strip() or re.match(r"@",l): continue
            w=N(l.replace("<<","").replace(">>","")); tot+=len(w)
            if len(w)<5: continue
            bad=[i for i in range(len(w)-4) if tuple(w[i:i+5]) not in S]
            if bad:
                a=bad[0]; z=bad[-1]+5
                if len(bad)>=4: mis+=z-a; print(f.name[2:5]," ".join(w[max(0,a-2):min(z+2,a+34)]))
    print("words in the pages",tot,"in places that differ",mis)
