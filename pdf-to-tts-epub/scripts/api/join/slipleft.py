import io,contextlib,re,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: cfg.py, titles.py, books.py, decide.py
from arch import *; from cfg import CFG
T=0
for v in CFG:
    with contextlib.redirect_stdout(io.StringIO()): P,L,N,log,bad,left=split(v,CFG[v])
    q=lambda s:re.sub(r"[\s\"'{}\[\]?]+","",re.sub(r"\{\d+\}","",s)).lower()
    R=[]
    for x in bad:
        p,a,b=x[0],x[1],x[2]; t=q(" ".join(y if isinstance(y,str) else y[1] for pp,y in P.items() if pp==p)) if isinstance(P,dict) else ""
        if q(b) and q(b) in t: continue
        R.append((p,a,b,"printed form is there" if q(a) in t else ""))
    T+=len(R); print(v,len(bad),"not placed; of these the meant form is not on the page:",len(R)); 
    for r in R: print("    ",r)
