"""mkdoubts.py : the places marked by the read-through -> api/doubts.json of each volume. READS = {vol: [{"page" (first page), "text", "why", "likely"}]}"""
import json,re,sys,os
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from vdocs import slips,page,V
WD=re.compile(r"[^\W_]+(?:[.,'/:&-][^\W_]+)*")
def slipped(v,n,S):
    t=page(v,n)
    for x in S.get(n,[]):
        a,b,c=x["printed"],x["meant"],x["context"]; i=t.find(c); j=t.find(a,i) if i>=0 else -1
        if 0<=j<=i+len(c): t=t[:j]+b+t[j+len(a):]
        elif t.count(a)==1: t=t.replace(a,b)
    return t
def toks(t):
    u=re.sub(r"\{(?:\d+[a-z]?|[a-z*]+)\}|<<|>>",lambda m:" "*len(m[0]),t); return [(m[0].lower(),m.start(),m.end()) for m in WD.finditer(u)]
def find(t,words):
    T=toks(t); w=[x[0] for x in toks(words)]
    if not w: return None
    for n in (len(w),max(4,len(w)*2//3),max(3,len(w)//2)):
        for a in ((0,len(w)-n) if n<len(w) else (0,)):
            q=w[a:a+n]; H=[i for i in range(len(T)-n+1) if [x[0] for x in T[i:i+n]]==q]
            if H: return T[H[0]][1],T[H[0]+n-1][2],len(H)
    return None
def make(v,R):
    S=slips(v); D={}; lost=[]; pg=set(int(p.stem[2:]) for p in (V/v/"api/clean").glob("p-*.txt")); seen=set()
    for r in R:
        words=re.sub(r"\[Note: ?|\]$","",r["text"]); hit=None
        for p in range(r["page"],r["page"]+4):
            if p in pg:
                t=slipped(v,p,S); hit=find(t,words)
                if hit: break
        if not hit: lost.append(r); continue
        a,b,_=hit
        while b<len(t) and t[b] in '.,;:?!)"\'': b+=1
        if (p,a//25) in seen: continue
        seen.add((p,a//25)); q=D.setdefault(str(p),{"places":[],"fixed":[[x["printed"],x["meant"]] for x in S.get(p,[])]}); q["places"].append({"a":a,"left":t[max(0,a-90):a],"text":t[a:b],"right":t[b:b+80],"why":r["why"],"likely":r.get("likely","")})
    for q in D.values():
        q["places"].sort(key=lambda z:z["a"])
        for i,z in enumerate(q["places"],1): z["n"]=i
    json.dump(D,open(V/v/"api/doubts.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print(v,len(D),"pages",sum(len(q["places"]) for q in D.values()),"places; not found:",[(r["page"],r["text"][:60]) for r in lost]); return D

def answers(jsonl,first=lambda v,i:i):
    """READS from the answers of a read-through: first(vol, id) gives the first page of a paragraph (text_req.py: json.load(open(f"L {vol}.json"))[id][0])"""
    R={}
    for l in open(jsonl,encoding="utf-8"):
        x=json.loads(l); v=x["custom_id"].split("__")[0]
        if x["result"]["type"]!="succeeded": print("no answer:",x["custom_id"]); continue
        for q in "".join(b.get("text","") for b in x["result"]["message"]["content"]).split("\n"):
            q=q.strip().strip("`,")
            if q.startswith("{") and len(q)>4:
                j=json.loads(q); p=j["page"] if "page" in j else first(v,j["id"]); y=dict(page=p,text=j["text"],why=j["why"],likely=j.get("likely",""))
                if not any(z["text"][:30]==y["text"][:30] and z["page"]==p for z in R.setdefault(v,[])): R[v].append(y)
    return R
