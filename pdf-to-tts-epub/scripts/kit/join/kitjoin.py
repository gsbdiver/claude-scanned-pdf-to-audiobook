"""kitjoin.py: the pages of kits (or of api/) back into one text: slips corrected, pages joined. Each block keeps the page it began on."""
import glob,json,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))                # lexicon.py
_L=[]
def isword(w):
    if not _L:
        from lexicon import known; _L.append(known)
    return _L[0](w)
def rng(s):
    for part in s.split(","):
        x,_,y=part.partition("-"); yield from range(int(x),int(y or x)+1)
def pages(dirs):
    P={}
    for d in dirs:
        for f in glob.glob(d+"/p-*.txt"): P[int(re.search(r"p-(\d{3})",f)[1])]=open(f,encoding="utf-8").read().replace("\r","").strip()
    return dict(sorted(P.items()))
def slips(P,dirs,skip=(),change={}):
    """skip: (page, printed) kept as printed; change: {(page, printed): other correction}"""
    log=[]; bad=[]
    for d in dirs:
        for l in open(d+"/typos.jsonl",encoding="utf-8"):
            if not l.strip(): continue
            x=json.loads(l); p,a=x["page"],x["printed"]
            if p not in P: continue                             # a page that was left out (contents)
            b=change.get((p,a),x.get("right",x.get("meant")))
            if b is None: b=[v for k,v in x.items() if k not in ("page","printed","context","why","note")][0]
            if (p,a) in skip: log.append((p,a,None)); continue
            if a==b: continue
            t=P[p]; c=re.sub(r"\s*\((?:the |page |MARIGOLD).*$","",x.get("context","")).strip(" .")
            q=[c] if c else []; q+=[c[:i] for i in (60,45,30) if len(c)>i and a in c[:i]]
            done=False
            for s in q:
                if a in s and t.count(s)>=1:
                    i=t.index(s); j=i+s.index(a); t=t[:j]+b+t[j+len(a):]; done=True; break
            if not done and t.count(a)==1: t=t.replace(a,b); done=True
            if not done and t.count(a)>1 and len(a)>5 and len({b})==1 and a.lower()!=b.lower(): i=t.index(a); t=t[:i]+b+t[i+len(a):]; done=True
            if done: P[p]=t; log.append((p,a,b))
            else: bad.append((p,a,b,t.count(a)))
    return log,bad
def _goes_on(P,K,n):
    """a paragraph is open when page K[n] begins: does it go on there, or after pages that hold only tables, maps and notes?"""
    for q in K[n:n+9]:
        B=[b.strip() for b in re.split(r"\n\s*\n",P[q]) if b.strip()]
        if any(b.startswith("<<") for b in B): return True
        inn=False
        for b in B:
            if b.startswith("[[TABLE"): inn=True
            if not inn and not re.match(r"\[\[|@|#|\* \*",b) and len(b)>90: return False
            if b.startswith("[[END TABLE"): inn=False
    return False
def blocks(P,log=print):
    """[(page, text)], paragraphs that run over a page break joined; a page that holds only a table, map or note may stand between"""
    out=[]; open_=False; K=list(P); prev=None
    for n,p in enumerate(K):
        B=[b.strip() for b in re.split(r"\n\s*\n",P[p]) if b.strip()]; B=[re.sub(r"\s*\n\s*"," ",b) for b in B]
        if open_ is not False and not _goes_on(P,K,n): open_=False
        for i,b in enumerate(B):
            if b.startswith("¤"): b=b[1:].lstrip(); open_=False                                     # a paragraph of its own, whatever the page before says
            cont=b.startswith("<<"); more=b.endswith(">>") and not b.endswith(">>>")
            b=re.sub(r"^<<\s*","",b); b=re.sub(r"\s*>>$","",b)
            if cont and open_ is False and i==0 and out and out[-1][0]==prev and not re.match(r"#|\[\[",out[-1][1]): open_=len(out)-1        # the page before ended with a full stop, the paragraph went on
            if cont and open_ is not False:
                q,s=out[open_]; b=re.sub(r"^(?:> |#+ |(?:NATO|SEATO) \| )","",b)
                w=re.search(r"([A-Za-z]{2,})-$",s); v=re.match(r"[a-z]+",b)
                if w and v and not s.endswith("--"):                # a word split over the page break
                    s=(s[:-1] if isword(w[1]+v[0]) else s)+b
                else: s=s+" "+b
                out[open_]=(q,s); open_=open_ if more else False
            else:
                if cont: log("  page",p,"starts with << but nothing is open")
                out.append((p,b))
                if more: open_=len(out)-1
        prev=p
    return out
