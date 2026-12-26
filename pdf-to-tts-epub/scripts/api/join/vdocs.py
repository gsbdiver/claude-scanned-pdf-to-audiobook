"""vdocs.py VOL : a volume's own list of documents from the proofread pages: number -> (text, page of the volume), and helpers for the pages"""
import re,json,sys,os
from pathlib import Path
V=Path(os.environ.get("PROOF_VOLS","."))                        # the folder that holds VOL/api
try: from books import LIST                                    # VOL: pages of the list of documents
except ImportError: LIST={}
def slips(v):
    S={}
    f=V/v/"api/clean/typos.jsonl"
    for l in open(f,encoding="utf-8"):
        if l.strip():
            x=json.loads(l)
            if x.get("there"): S.setdefault(int(x["page"]),[]).append(x)
    return S
def page(v,n): return (V/v/"api/clean"/f"p-{n:03d}.txt").read_text(encoding="utf-8")
def pages(v): return sorted(int(p.stem[2:]) for p in (V/v/"api/clean").glob("p-*.txt"))
def entries(v):
    T=""
    for n in LIST[v]:
        t=page(v,n); T+="\n\n".join(l for l in t.split("\n") if l.strip() and not l.startswith("@"))+"\n\n"
    T=re.sub(r"\s*>>\s*<<\s*"," ",T); C={}; last=None; left=[]
    for l in T.split("\n"):
        l=l.strip()
        if not l: continue
        m=re.match(r"(\d+)\. (.*)$",l)
        if m: last=int(m[1]); C[last]=m[2]
        else: left.append(l)
    R={}
    for k,x in C.items():
        m=re.search(r"\s*\|?\s*(?:page )?(\d{2,4})\.?$",x); R[k]=(x[:m.start()].strip(" |") if m else x,int(m[1]) if m else None)
    return R,left
if __name__=="__main__":
    for v in sys.argv[1:]:
        R,left=entries(v); print(v,len(R),min(R),max(R),"missing",[k for k in range(min(R),max(R)+1) if k not in R],"without page",[k for k in R if R[k][1] is None]); print("  left:",[x[:160] for x in left][:12])
        P=[R[k][1] for k in sorted(R)]; print("  pages not rising:",[(k,R[k][1]) for k,a in zip(sorted(R)[1:],P) if a and R[k][1] and R[k][1]<a])
