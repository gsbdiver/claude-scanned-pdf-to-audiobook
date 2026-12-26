"""joincheck.py PAGES(dict page->text) BOOK: what the joining left out or added, word by word. Used by the j*.py scripts."""
import re,difflib
W=lambda s:re.findall(r"[^\W_]+(?:['’][^\W_]+)*",s.lower())
def check(P,s,out=60,skip=lambda t:False):
    a=[];pg=[]
    for p,t in P.items():
        for w in W(t): a.append(w); pg.append(p)
    b=W(s); m=difflib.SequenceMatcher(None,a,b,autojunk=False) if len(a)<9000 else None
    R=[]
    if m: ops=m.get_opcodes()
    else:                                           # long books: align in windows with anchors that occur once in both
        from collections import Counter
        n=5; ga=Counter(tuple(a[i:i+n]) for i in range(len(a)-n)); gb=Counter(tuple(b[i:i+n]) for i in range(len(b)-n)); ib={tuple(b[i:i+n]):i for i in range(len(b)-n)}
        an=[(i,ib[g]) for i in range(len(a)-n) for g in [tuple(a[i:i+n])] if ga[g]==1 and gb.get(g)==1]
        import bisect; tails=[];idx=[];prev=[-1]*len(an)               # longest increasing chain
        for k,(i,j) in enumerate(an):
            q=bisect.bisect_left(tails,j)
            if q==len(tails): tails.append(j); idx.append(k)
            else: tails[q]=j; idx[q]=k
            prev[k]=idx[q-1] if q else -1
        k=idx[-1] if idx else -1; ch=[]
        while k>=0: ch.append(an[k]); k=prev[k]
        ch=ch[::-1]; ops=[]; x=y=0
        for i,j in ch+[(len(a),len(b))]:
            if i>x or j>y:
                if i>=x and j>=y:
                    for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a[x:i],b[y:j],autojunk=False).get_opcodes(): ops.append((t,x+i1,x+i2,y+j1,y+j2))
                else: continue
            x,y=i+1,j+1
    for t,i1,i2,j1,j2 in ops:
        if t!="equal":
            l,r=" ".join(a[i1:i2])," ".join(b[j1:j2])
            if not skip((l,r)): R.append((pg[min(i1,len(pg)-1)],l,r))
    print(len(a),"words on the pages,",len(b),"in the book,",len(R),"places differ")
    for p,l,r in R[:out]: print(f"  p{p}  - {l[:230]}  | + {r[:230]}")
    return R
