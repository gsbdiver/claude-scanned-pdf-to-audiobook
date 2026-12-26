"""efix.py : what the check of the marked places (step e) decided. fixes(vol) -> {page: [(left, old, right, new, verdict, why)]}; put(text, list) applies them"""
import json,re,sys,os
from pathlib import Path
V=Path(os.environ.get("PROOF_VOLS","."))
def answers(v):
    D=json.load(open(V/v/"api/doubts.json",encoding="utf-8")); R={}
    for p,q in D.items():
        f=V/v/f"api/e/p-{int(p):03d}.txt"
        if not f.exists(): R[int(p)]=None; continue
        A={}
        for l in f.read_text(encoding="utf-8").split("\n"):
            l=l.strip().strip("`,")
            if l.startswith("{"):
                try: x=json.loads(l); A[int(x["n"])]=x
                except Exception: print("not readable",v,p,l[:120])
        R[int(p)]=[(z,A.get(z["n"])) for z in q["places"]]
    return R
def fixes(v,own={}):
    """own = {(page, n): "text" | None}: my own decision instead of the answer; None = leave"""
    F={}
    for p,L in answers(v).items():
        for z,x in L or []:
            k=(p,z["n"])
            if k in own: new=own[k]; vd="own"
            elif x is None or x.get("verdict") in ("keep",None): continue
            else: new=x.get("text","") ; vd=x["verdict"]
            if new is None: continue
            new=re.sub(r"\s*¶\s*","\n\n",new)
            if new==z["text"]: continue
            F.setdefault(p,[]).append((z["left"],z["text"],z["right"],new,vd,(x or {}).get("why","")))
    return F
def put(t,L,p=0,lost=None):
    for left,old,right,new,vd,why in L:
        for a,b in ((60,40),(30,15),(12,6),(0,12),(12,0),(0,0)):
            q=left[len(left)-min(a,len(left)):]+old+right[:b]
            if t.count(q)==1:
                i=t.find(q)+min(a,len(left)); j=i+len(old); L_,R_=t[:i],t[j:]
                if new=="":
                    L_=L_.rstrip(" "); R_=R_.lstrip(" ") if not L_ or L_.endswith("\n") else R_
                    if L_.endswith("\n") and R_.startswith("\n"): R_=R_.lstrip("\n")
                if new.startswith("\n\n") and L_.rstrip().endswith("<<") and not L_.rstrip()[:-2].strip(): L_=""; new="¤"+new.lstrip()
                t=re.sub(r"\n{3,}","\n\n",L_+new+R_); break
        else:
            if lost is not None: lost.append((p,old,new))
    return t
if __name__=="__main__":
    for v in sys.argv[1:]:
        n=c=0
        for p,L in sorted(answers(v).items()):
            if L is None: print(v,p,"no answer"); continue
            for z,x in L:
                n+=1
                if x is None: print(f"{v} {p}.{z['n']} NO ANSWER | {z['text']}"); continue
                if x["verdict"]!="keep": c+=1
                print(f"{p}.{z['n']} {x['verdict'].upper():8}| {z['text'][:120]} | -> {x.get('text','')[:150] if x['verdict']!='keep' else ''} | {x.get('why','')[:110]}")
        print(v,n,"places",c,"changed")
