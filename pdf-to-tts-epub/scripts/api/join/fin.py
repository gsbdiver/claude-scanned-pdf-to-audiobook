"""fin.py VOL ... : pages + slips + settled places + chosen footnotes + telegrams in ordinary letters -> NAME.md"""
import sys,json,re,io,contextlib,difflib,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: cfg.py, titles.py, books.py, decide.py
from arch import *; from cfg import CFG; import asm
K=json.load(open("notes_decided.json")); CAP=json.load(open("caps.json"))
nz=lambda s:re.sub(r"\[\[\?|\]\]","",s)
def book(v,quiet=False):
    C=CFG[v]; P,L,N,log,bad,left=split(v,C)
    M=(lambda old:{nz(old[int(i)][1]):t for i,t in CAP[v].items()})(json.load(open(f"L {v}.json"))) if CAP.get(v) else {}; used=set(); out=[]
    for p,b,s in L:
        k=nz(b)
        if k in M: b=nz(M[k]); used.add(k)
        elif M and sum(c.isupper() for c in b)>.8*sum(c.isalpha() for c in b) and len(b)>80:
            c=difflib.get_close_matches(k,M,1,.95)
            if c: b=nz(M[c[0]]); used.add(c[0]); print("  telegram placed by likeness, look at it:",p,[(k[i1:i2],c[0][j1:j2]) for o,i1,i2,j1,j2 in difflib.SequenceMatcher(None,k,c[0],autojunk=False).get_opcodes() if o!="equal"][:6])
        out.append((p,b,s))
    if not quiet:
        for k in M:
            if k not in used: print("  telegram not placed:",k[:90])
        if bad: print("  slips not placed:",bad[:10])
    pick={}
    names={re.sub(r'[^0-9A-Za-z]+','-',s):s for s in N}
    for sec,q in K.get(v,{}).items():
        for n,j in q.items():
            if j["read"]: pick.setdefault(names[sec],{})[n]=j["text"]
    B=asm.place_notes(out,N,pick); B=asm.merge_heads(B)
    return P,B,N,log,left
if __name__=="__main__":
    for v in sys.argv[1:]:
        print("==",v); P,B,N,log,left=book(v); name=CFG[v]["name"]; asm.write(B,f"{name}.body.md","# "+CFG[v].get("title","TITLE")); s=open(f"{name}.body.md",encoding="utf-8").read()
        for p,x,y in CFG[v].get("post",[]):
            if p!="*": continue
            if s.count(x)!=1: print("  post *: found",s.count(x),"times:",x[:80]); continue
            s=s.replace(x,y)
        open(f"{name}.body.md","w",encoding="utf-8").write(s)
        for x in ("[[","]]","<<",">>"," | ","{","}","¤","¶"):
            for m in list(re.finditer(re.escape(x),s))[:4]: print("  left:",x,"...",s[max(0,m.start()-50):m.start()+60].replace("\n"," "))
        sh=[(p,b) for p,b in B if not b.startswith(("#","[","> ")) and (len(b)<60 and not re.search(r"[.?!:;,\"')\]]$",b) or (sum(c.isupper() for c in b)>.8*max(1,sum(c.isalpha() for c in b)) and len(b)>3))]
        print("  short or in capitals:",[(p,b[:90]) for p,b in sh][:60])
