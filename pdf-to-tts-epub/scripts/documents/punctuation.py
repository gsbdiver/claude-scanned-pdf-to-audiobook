"""punctuation.py BOOK.md KEYDIR -- compares the punctuation of the blind key with the book, paragraph by paragraph (grade_docs.py looks at words only)."""
import re,sys,glob,os,collections
def clean(t):
    t=t.translate(str.maketrans("’‘“”","''\"\"")).replace("—","--").replace("–","-")
    t=re.sub(r"\[\[\?\s*(.*?)\]\]",r"\1",t)
    t=re.sub(r"(?m)^(?:#+ |> )+","",t); return re.sub(r"\*+","",t)
def toks(t):
    t=clean(t)
    t=re.sub(r"\.(?:\s*\.){2,}"," … ",t); t=re.sub(r"\s*-{2,}\s*"," -- ",t)
    return re.findall(r"[A-Za-z0-9À-ÿ]+(?:[.,:'’-][A-Za-z0-9À-ÿ]+)*|--|…|[^\sA-Za-z0-9]",t)
B=toks(open(sys.argv[1],encoding="utf-8").read()); L=[x.lower() for x in B]
IX=collections.defaultdict(list)
for i in range(len(L)-3): IX[tuple(L[i:i+4])].append(i)
from difflib import SequenceMatcher
n=0
for f in sorted(glob.glob(sys.argv[2]+"/*.txt")):
    for l in open(f,encoding="utf-8").read().split("\n"):
        l=l.strip()
        if not l or l.startswith(("@head","@omit","@table")) or " | " in l: continue
        l=re.sub(r"^@(ref|sign|note)\s*(\d+ \|)?\s*","",l); T=toks(l); t=[x.lower() for x in T]
        if len(t)<4: continue
        V=collections.Counter()
        for i in range(len(t)-3):
            for b in IX.get(tuple(t[i:i+4]),()): V[(b-i)//10]+=1
        if not V: print(os.path.basename(f),"NOT FOUND:",l[:80]); continue
        k=max(V,key=lambda z:V[z]+V.get(z+1,0))*10; D=B[max(0,k-20):k+len(T)+40]
        sm=SequenceMatcher(None,T,D,autojunk=False); ops=sm.get_opcodes()
        # trim free ends
        mb=[m for m in sm.get_matching_blocks() if m.size]
        if not mb: continue
        lo,hi=mb[0].b,mb[-1].b+mb[-1].size
        for tag,a,b,c,d in ops:
            if tag=="equal": continue
            if a==0 and c<lo: c=max(c,lo-(b-a)); 
            if b==len(T) and d>hi: d=min(d,hi+(b-a))
            x,y=T[a:b],D[c:d]
            if "".join(x)=="".join(y): continue
            n+=1; print(f"{os.path.basename(f)[:-4]}: [{' '.join(T[max(0,a-4):a])}] page {' '.join(x)!r} book {' '.join(y)!r} [{' '.join(T[b:b+3])}]")
print(n,"differences")
