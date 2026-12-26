"""arch.py: the pages of a typescript volume that was proofread through the API (VOL/api/clean) -> blocks -> book. Config per volume in cfg.py."""
import json,os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: cfg.py, titles.py, books.py, decide.py
from kitjoin import *; import asm
from asm import title,MON
import efix
V=os.environ.get("PROOF_VOLS",".")+"/"
MO=dict(zip("Jan Feb Mar Apr May Jun Jul Aug Sep Sept Oct Nov Dec June July April March".split(),"January February March April May June July August September September October November December June July April March".split()))
def longdate(s,year=None):
    """18 Aug 64 -> 18 August 1964"""
    s=s.strip(); s=re.sub(r"\b("+"|".join(MO)+r")\b\.?",lambda m:MO[m[1]],s)
    s=re.sub(r"\b((?:"+MON+r")(?:\s*-\s*\d{1,2}\s*(?:"+MON+r"))?),? (\d\d)\b(?!\d|:)",lambda m:f"{m[1]} 19{m[2]}" if 45<=int(m[2])<=68 else m[0],s)
    if year and s and re.search(MON,s) and not re.search(r"\b19\d\d\b",s): s+=f" {year}"
    return s
def dot(s): s=s.strip(); return s if not s or re.search(r"[.?!:;,][\"')\]]*$",s) else s+"."
def load(v,C):
    P=pages([V+v+"/api/clean"]); P={p:t for p,t in P.items() if p not in C.get("drop",[]) and t!="[[EMPTY]]"}
    for (p,a),b in C.get("fix",{}).items():
        assert P[p].count(a)==1,(v,p,a,P[p].count(a)); P[p]=P[p].replace(a,b)
    log,bad=slips(P,[V+v+"/api/clean"],C.get("skip",()),C.get("change",{})) if True else ([],[])
    if C.get("e",True):
        lost=[]
        for p,L in efix.fixes(v,C.get("own",{})).items():
            if p in P: P[p]=efix.put(P[p],L,p,lost)
        for x in lost: print("  settled place not found:",v,x)
    for p,a,b in C.get("post",[]):
        if p=="*": continue                       # these are put right in the finished text (fin.py)
        if P[p].count(a)!=1: print("  post: found",P[p].count(a),"times:",v,p,a[:70]); continue
        P[p]=P[p].replace(a,b)
    if C.get("pre"): P=C["pre"](P)
    return P,log,bad
def table_blocks(B,v,C,left):
    """[[TABLE]] rows [[SUMMARY]] [[END TABLE]] -> [Table: summary]; figures; notes at the foot of a page"""
    out=[]; i=0
    while i<len(B):
        p,b=B[i]
        if b.startswith("[[TABLE"):
            j=i+1; rows=[]; summ=None
            while j<len(B) and not B[j][1].startswith("[[END TABLE"):
                m=re.match(r"\[\[SUMMARY: (.*?)\]\](.*)$",B[j][1],re.S)
                if m: summ=m[1]; rows+= [m[2]] if m[2].strip() else []
                elif B[j][1].startswith("[[NOTE"): rows.append(B[j][1])
                else: rows.append(B[j][1])
                j+=1
            if j>=len(B) or summ is None: print("  TABLE without end or summary on page",p); out.append((p,b)); i+=1; continue
            left.append(f"page {p}: table\n"+"\n".join(rows)); out.append((p,f"[Table: {summ.strip()}]")); i=j+1; continue
        m=re.fullmatch(r"\[\[FIGURE: (.*?)\]\]",b,re.S)
        if m: out.append((p,f"[Figure: {m[1].strip()}]")); i+=1; continue
        m=re.fullmatch(r"\[\[NOTE:? ?(.*?)\]\]",b,re.S)
        if m: out.append((p,f"[Note: {m[1].strip()}]")); i+=1; continue
        out.append((p,b)); i+=1
    return out
def chron(B,C):
    """rows of the chronology: date | document or event | description"""
    out=[]; inn=False; last=None; year=None; Y=C.get("year"); lvl=0
    for p,b in B:
        if b.startswith("## "): inn="CHRONOLOGY" in b.upper() or p in C.get("chron",[])
        if p in C.get("chron",[]): inn=True
        if inn and re.fullmatch(r"(?:#+ )?(19[4-6]\d)\.?",b): year=int(re.search(r"\d{4}",b)[0]); continue
        if inn and " | " in b+" " and not b.startswith("#"):
            c=[x.strip() for x in b.split("|")]; c=[x for x in c]
            while len(c)>3 and not c[-1]: c.pop()
            d=longdate(c[0],year or Y); d=d or None
            if d: last=d
            rest=[dot(x) for x in c[1:] if x]
            if not rest: continue
            out.append((p," ".join(([dot(d)] if d else ([dot(last)] if last else []))+rest))); continue
        out.append((p,b))
    return out
def heads(B,C):
    out=[]
    for p,b in B:
        if any(re.fullmatch(x,b) for x in C.get("titles",[])): continue
        m=re.match(r"(#+) (.*)$",b,re.S)
        if m:
            h=m[2].strip(); n=C.get("level",{}).get((p,h),len(m[1])); h=C.get("head",{}).get((p,h),h)
            if n==0: out.append((p,h)); continue
            if C.get("sub") and C["sub"][0]<=p<=C["sub"][1] and n==3 and not re.match(r"[A-Z]\. ",h): n=4
            h=re.sub(r"\bU\. S\.","U.S.",h); h=title(h).rstrip("."); b="#"*n+" "+h
        out.append((p,b))
    if C.get("first"): out.insert(0,(out[0][0],C["first"]))
    return out
LOG=[]
def body(v,C):
    P,log,bad=load(v,C); left=[]; B=blocks(P); B=table_blocks(B,v,C,left); B=chron(B,C); B,cl=captions(B); LOG.extend((v,)+x for x in cl); B=heads(B,C); return P,B,log,bad,left
CAPT=re.compile(r"\[(Table|Figure|Note)")
def captions(B):
    """a title in capitals or without a full stop that stands directly before or after a table or figure goes into its description, or out if the description says it"""
    out=[list(x) for x in B if x[1].strip() not in (">","")]; W=lambda s:{w for w in re.findall(r"[a-z0-9]+",s.lower()) if len(w)>2 and w not in ("the","and","for","number","figure","table")}
    isc=lambda b:not b.startswith(("#","[",">","{")) and len(b)<140 and not re.match(r"\(?[0-9a-z]{1,2}[.)] ",b) and not re.search(r"[.?!:;,][\"')\]]*$",b) and (sum(c.isupper() for c in b)>.6*max(1,sum(c.isalpha() for c in b)) or len(b)<70)
    i=0; log=[]
    while i<len(out):
        p,b=out[i]
        if re.match(r"\[(Table|Figure): ",b):
            j=i-1; cap=[]
            while j>=0 and isc(out[j][1]) and len(cap)<5: cap.insert(0,out[j][1]); j-=1
            k=i+1; after=[]
            while k<len(out) and isc(out[k][1]) and re.match(r"(?i)figure|table|OASD|\d+ \w+ 19\d\d$|\w+ \d+, 19\d\d$|attachment",out[k][1]) and len(after)<3: after.append(out[k][1]); k+=1
            if cap or after:
                new=[title(c) if sum(x.isupper() for x in c)>.6*max(1,sum(x.isalpha() for x in c)) else c for c in cap+[a for a in after if re.match(r"(?i)figure|table",a)]]; new=[c for c in new if not re.fullmatch(r"\(.*\)",c) and W(c) and len(W(c)&W(b))<.67*len(W(c))]
                m=re.match(r"\[(Table|Figure): ",b); nb=b[:m.end()]+"".join(re.sub(r"\{\w+\}","",c).rstrip(". ")+". " for c in new)+b[m.end():]
                log.append((p,cap,after,new)); out[j+1:k]=[[p,nb]]; i=j+1
        i+=1
    return [tuple(x) for x in out],log
def split(v,C):
    """body blocks with the notes taken out: [(page, text, notes section)], {section: {n: [paragraphs]}}"""
    P,B,log,bad,left=body(v,C); k=[0]
    def num(b):
        if re.match(r"#+ .*FOOTNOTES",b.upper()): k[0]+=1; return f"## FOOTNOTES {k[0]}"
        return b
    B=[(p,num(b)) for p,b in B]; L,N=asm.take_notes(B,lambda b:"FOOTNOTES" in b)
    if C.get("endnotes"):                                  # all lists at the end of the volume, one for each chapter
        n=0; X=[]
        for p,b,s in L:
            if re.match(C.get("chapter",r"## [IVX]+\b"),b): n+=1
            X.append((p,b,f"FOOTNOTES {n}" if n else s))
        L=X
    return P,L,N,log,bad,left
