"""pairs.py BOOK.md BOOK.json OUT.txt [READERS_DIR N] -> the printed and the spoken text side by side, for second readers (references/second-reader-brief.md).
OUT.txt: every paragraph twice, P as printed in the book, S the words the voice will really say, taken from the finished script, with a bar where it ends a sentence and // for a longer pause.
READERS_DIR N: the same in N files of equal length, half as long: the spoken words once, with a bar where the voice ends a sentence; where the print has a bracket, a dash, a quotation mark, dots or another
word, the print stands behind it in ⟨ ⟩. Ordinary prose in which print and speech differ only in figures written as words is left out; telegrams are kept whole, because a comma the typist left out can mislead."""
import sys,re,json,difflib
book,script,out=sys.argv[1:4]; READERS=sys.argv[4:]
P=[x.strip() for x in open(book,encoding="utf-8").read().replace("\r","").split("\n\n") if x.strip()]; S=[]
for n,ev in json.load(open(script,encoding="utf-8")):
    par=[]
    for k,v,x in ev:
        if k=="p":
            if x: par.append(x)
        elif v>=.7 and par: S.append((n," | ".join(par)+(" //" if v>=1.25 else ""))); par=[]
    if par: S.append((n," | ".join(par)))
key=lambda b: re.sub(r"[^a-z]","",re.sub(r"\d+|\([^)]*\)|\bnineteen\b","",b.lower()))[:45]
A=[key(b) for b in P]; B=[key(b) for _,b in S]; O=[]; n=0; last=None
def put(ps,ss):
    global n,last
    if ss and ss[0][0]!=last: last=ss[0][0]; O.append(f"######## section {last}")
    n+=1; O.append(f"--- {n}"); O.extend("P: "+p for p in ps); O.extend("S: "+b for _,b in ss)
def near(a,b): return difflib.SequenceMatcher(None,a,b,autojunk=False).ratio()
for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
    if op=="equal":
        for i,j in zip(range(i1,i2),range(j1,j2)): put([P[i]],[S[j]])
        continue
    i,j=i1,j1                                                     # inside a changed stretch: pair what begins alike
    while i<i2 or j<j2:
        if i<i2 and j<j2 and near(A[i],B[j])>.6: put([P[i]],[S[j]]); i+=1; j+=1; continue
        c=[(near(A[p],B[q])-.02*(p-i+q-j),p,q) for p in range(i,min(i2,i+6)) for q in range(j,min(j2,j+6))]; c=max(c) if c else (0,i2,j2)
        p,q=(c[1],c[2]) if c[0]>.6 else (i2,j2); put(P[i:p],S[j:q]); i,j=p,q
open(out,"w",encoding="utf-8").write("\n".join(O)+"\n"); print(out,n,"pairs")
if not READERS: sys.exit()
import os
t="\n".join(O); N=int(READERS[1]); os.makedirs(READERS[0],exist_ok=True)
NW=set("zero oh one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion point first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth thirtieth".split())
tok=lambda s: re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ.'’]*[A-Za-zÀ-ÿ]\.?(?=\W|$)|[A-Za-zÀ-ÿ]|\d+(?:,\d{3})*(?:\.\d+)?(?:st|nd|rd|th|d)?|\.{3,}|-{1,2}|[^\sA-Za-zÀ-ÿ\d]",s)
def key(w):
    x=w.lower().replace(".","").replace("’","'") if re.search("[A-Za-z]",w) else w
    return {"rpt":"repeat"}.get(x,x)
def clean(p): 
    p=re.sub(r"^[#* ]+|\*+$","",p.strip()).replace("*",""); p=re.sub(r"\bViet[- ]Nam","Vietnam",p); p=re.sub(r"\bIndo[- ][Cc]hin","Indochin",p); return p
def numeric(L): return all(re.fullmatch(r"\d.*",x) or x in ",-:./()" or x.lower().strip(".") in ("no","nos","d","st","nd","rd","th","fy") or re.fullmatch(r"[IVX]+\.?",x) for x in L)
numw=lambda y: y.lower().strip(".") in NW or y in "-,.;|" or y.lower() in ("number","numbers","slash","dash","fiscal","year","to","and")
def merge(p,s):
    A=tok(clean(p)); B=tok(s); a=[key(x) for x in A]; b=[key(x) for x in B]; o=[]; diff=False
    # a hyphen of the print is only kept when it stands alone between two words
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        X,Y=A[i1:i2],B[j1:j2]
        o+=Y
        if op=="equal": continue
        x=[w for w in X if w not in ("-",) or len(X)==1 and not Y]
        if not x or (numeric(X) and all(numw(y) for y in Y)) or (X==["-"]): continue
        if all(w in ".,;:" for w in X) and all(y in ".,;:|" for y in Y): continue
        o.append("⟨"+" ".join(X)+"⟩"); diff=True
    r=" ".join(o); r=re.sub(r"⟨\"⟩ (\w+[,.]?) ⟨(\" ?[)]?)⟩",r"\1",r); r=re.sub(r"⟨\(⟩ ([A-Z]{2,6}),? ⟨\)⟩,?",r"\1,",r); diff="⟨" in r; r=re.sub(r" ([,.;:?!])",r"\1",r); r=re.sub(r"(?<=\w) - (?=\w)","-",r); return r,diff
secs=re.split(r"\n(?=######## section )",t); R=[]; kept=tot=0
for S in secs:
    m=re.match(r"######## section (\S+)",S.strip()); name=m[1] if m else "?"
    txt=" ".join(re.findall(r"(?m)^P: (.*)$",S)); w=re.findall(r"[A-Za-z]+",txt.lower()); tele=bool(w) and sum(x in("the","a","an") for x in w)/len(w)<.055
    P=re.split(r"\n(?=--- \d+)",S); K=[]
    for x in P[1:]:
        tot+=1; no=re.match(r"--- (\d+)",x)[1]; ps=re.findall(r"^P: (.*)$",x,re.M); ss=re.findall(r"^S: (.*)$",x,re.M)
        if len(ps)==len(ss): M=[merge(a,b) for a,b in zip(ps,ss)]
        else: M=[merge(" ".join(ps)," ".join(ss))]
        if tele or any(d for _,d in M): kept+=1; K+=[f"{no}. {y}" for y,_ in M]
    if K: R.append((name,f"######## section {name}{' (telegram style)' if tele else ''}\n"+"\n".join(K)))
tl=sum(len(b) for _,b in R); print(kept,"of",tot,"pairs kept,",tl,"characters")
acc=0; buf=[]; files=[]
for name,b in R:
    buf.append(b); acc+=len(b)
    if acc>=tl/N*(len(files)+1) and len(files)<N-1: files.append(buf); buf=[]
files.append(buf)
for k,f in enumerate(files):
    p=f"{READERS[0]}/reader{k+1}.txt"; open(p,"w",encoding="utf-8").write("\n\n".join(f)+"\n"); h=re.findall(r"^######## section (\S+)","\n".join(f),re.M); print(p,os.path.getsize(p),"bytes",h[0],"to",h[-1])
