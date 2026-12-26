#!/usr/bin/env python3
"""proof_api.py -- proofread the pages of a scan through the Message Batches API: two independent readings and a decision wherever they differ.

    proof_api.py STEP VOL [--pages 7-20,31] [--effort high] [--budget 540]        run in a folder that has VOL/ws (prep_pages.py) and VOL/api/notes.md
      pics      full-page pictures for the second reading and enlarged halves for the decisions, from ws/png or, with --pdf SCAN, from the scan
      a         sends the first reading: two half-page pictures and both machine readings   -> api/a/p-NNN.txt when fetched
      b         sends the second reading: one large picture, no machine reading             -> api/b/p-NNN.txt
      get       fetches what is ready (a, b, c or d) and writes the page files
      compare   lists where the two differ, and where both machines agree against both      -> api/diff/p-NNN.json
      c         sends those places with the enlarged picture for a decision                 -> api/c/p-NNN.json
      apply     writes the finished pages, the typist's slips and the notes                 -> api/clean/
      d         blind check: sends N random pages (--n 14) with enlarged strips             -> api/key/p-NNN.txt, to be compared with grade.py
      e         sends the places that the read-through marked (api/doubts.json) with the enlarged picture -> api/e/p-NNN.txt
A file VOL/api/documents (empty) chooses the rules for volumes of original documents (RULES-documents.md).
VOL/api/notes.md: first line = title of the volume, the rest = what is special in it (headings, chronology, tables), as in a kit.
Needs ANTHROPIC_KEY_FILE and API_CAP (see api.py). 6 to 7 cents a page with Opus 5.6 at batch prices (measured).
"""
import argparse,difflib,json,os,random,re,sys,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import api
ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("step"); ap.add_argument("vol"); ap.add_argument("--pages"); ap.add_argument("--effort",default="high"); ap.add_argument("--budget",type=float,default=540); ap.add_argument("--n",type=int,default=14); ap.add_argument("--which",default="abcde"); ap.add_argument("--seed",type=int,default=1971); ap.add_argument("--tag",default=""); ap.add_argument("--pdf"); ap.add_argument("--quality",type=int,default=65)
o=ap.parse_args(); T0=time.time(); V=o.vol; W=f"{V}/ws/"; A=f"{V}/api/"; NAME=os.path.basename(V.rstrip("/"))+o.tag
def rng(s):
    for part in s.split(","):
        x,_,y=part.partition("-"); yield from range(int(x),int(y or x)+1)
P=sorted(rng(o.pages)) if o.pages else sorted(rng(open(A+"pages.txt").read().strip())) if os.path.exists(A+"pages.txt") else sorted(int(f[1:4]) for f in os.listdir(W+"img") if f.endswith("a.jpg"))
rd=lambda f:open(f,encoding="utf-8",errors="ignore").read() if os.path.exists(f) else ""
def wr(f,t): os.makedirs(os.path.dirname(f),exist_ok=True); open(f,"w",encoding="utf-8").write(t)
def notes(): t=rd(A+"notes.md").strip(); a,_,b=t.partition("\n"); return a.strip(),b.strip()
def system():
    a,b=notes(); return [{"type":"text","text":rd(HERE+("/RULES-documents.md" if os.path.exists(A+"documents") else "/RULES.md")).replace("{{TITLE}}",a).replace("{{NOTES}}",b),"cache_control":{"type":"ephemeral","ttl":"1h"}}]
def req(i,content,sys_,mx=24000): return {"custom_id":i,"params":{"model":api.MODEL,"max_tokens":mx,"output_config":{"effort":o.effort},"system":sys_,"messages":[{"role":"user","content":content}]}}
def near(p):
    """the last words of the page before and the first of the page after, so that the reader knows whether a paragraph runs over"""
    a=re.sub(r"\s+"," ",rd(W+f"draft/p-{p-1:03d}.txt")).strip()[-220:]; b=re.sub(r"\s+"," ",rd(W+f"draft/p-{p+1:03d}.txt")).strip()[:220]
    return "For orientation only, from a machine reading, not part of this page. The page before ends: "+(a or "(empty)")+"\nThe page after begins: "+(b or "(empty)")
# ---- pictures
def fit(im,mx=4700):
    """as large as the service looks at it: at most 4,784 squares of 28 x 28 and 2,576 on the long edge"""
    from PIL import Image
    w,h=im.size; s=min(1,(mx*784/(w*h))**.5,2570/max(w,h))
    while True:
        a,b=round(w*s),round(h*s)
        if -(-a//28)*-(-b//28)<=4784: break
        s*=.995
    return im.resize((a,b),Image.LANCZOS)
def picture(p):
    """the page at 300 dots an inch, from ws/png or (--pdf) straight from the scan, turned upright if VOL/api/turned.json says so"""
    from PIL import Image
    f=W+f"png/p-{p:03d}.png"
    if os.path.exists(f): return Image.open(f).convert("L")
    import subprocess,tempfile
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm","-f",str(p),"-l",str(p),"-r","300","-gray",o.pdf,d+"/p"],check=True,stderr=subprocess.DEVNULL); im=Image.open(d+"/"+os.listdir(d)[0]).convert("L"); im.load()
    a=json.loads(rd(A+"turned.json") or "{}").get(str(p)); return im.rotate(a,expand=True) if a else im
def cut(p):
    from PIL import Image
    import csv
    if time.time()-T0>o.budget: return 0
    if os.path.exists(A+f"zoom/p{p:03d}b.jpg") and os.path.exists(W+f"img/p{p:03d}b.jpg"): return 1
    im=picture(p); w,h=im.size; q=o.quality; R=[r for r in csv.DictReader(open(W+f"tsv/p-{p:03d}.tsv",encoding="utf-8",errors="ignore"),delimiter="\t",quoting=csv.QUOTE_NONE)]
    if not os.path.exists(W+f"img/p{p:03d}b.jpg"):                                                    # the half-page pictures, cut as prep_pages.py does it
        X=[(int(r["left"]),int(r["left"])+int(r["width"])) for r in R if re.search(r"\w",r.get("text") or "")]
        x0=max(.05,min(.13,min(x[0] for x in X)/w-.02)) if len(X)>40 else .05; x1=min(.97,max(.925,max(x[1] for x in X)/w+.02)) if len(X)>40 else .97
        for t,(y0,y1) in (("a",(.055,.525)),("b",(.485,.965))): c=im.crop((int(w*x0),int(h*y0),int(w*x1),int(h*y1))); c.resize((1500,int(c.height*1500/c.width)),Image.LANCZOS).save(W+f"img/p{p:03d}{t}.jpg",quality=q)
    bx=by=10**9; ex=ey=0
    for r in R:
        if (r.get("text") or "").strip() and float(r["conf"])>=0:
            x,y,a,b=(int(r[k]) for k in ("left","top","width","height"))
            if a<w*.9 and b<h*.2: bx=min(bx,x); by=min(by,y); ex=max(ex,x+a); ey=max(ey,y+b)
    m=im.crop((int(w*.03),int(h*.02),int(w*.97),int(h*.98))).resize((w//8,h//8),Image.BOX).point(lambda v:255 if v<150 else 0).getbbox()        # ink that no machine read
    if m: bx=min(bx,int(w*.03+m[0]*w*.94/(w//8))); ex=max(ex,int(w*.03+m[2]*w*.94/(w//8))); by=min(by,int(h*.02+m[1]*h*.96/(h//8))); ey=max(ey,int(h*.02+m[3]*h*.96/(h//8)))
    if ex<=bx: bx,by,ex,ey=0,0,w,h
    c=im.crop((max(0,bx-60),max(0,by-60),min(w,ex+60),min(h,ey+60))); fit(c).save(A+f"full/p{p:03d}.jpg",quality=q); n=c.height; k=n//2; ov=130
    for t,x in (("a",c.crop((0,0,c.width,min(n,k+ov)))),("b",c.crop((0,max(0,k-ov),c.width,n)))): fit(x).save(A+f"zoom/p{p:03d}{t}.jpg",quality=q)
    return 1
def pics():
    from multiprocessing import Pool
    for d in (A+"full",A+"zoom",W+"img"): os.makedirs(d,exist_ok=True)
    with Pool(os.cpu_count()) as x: n=sum(x.imap_unordered(cut,P))
    print(NAME,n,"of",len(P),"pages have their pictures"+("" if n==len(P) else " (run again)"))
# ---- the two readings
def read_a():
    R=[]
    for p in P:
        if os.path.exists(A+f"a/p-{p:03d}.txt"): continue
        R.append(req(f"p-{p:03d}",[{"type":"text","text":f"Page {p}, top half:"},api.picture(W+f"img/p{p:03d}a.jpg"),{"type":"text","text":"Bottom half (it overlaps the top half by a few lines):"},api.picture(W+f"img/p{p:03d}b.jpg"),
            {"type":"text","text":f"Two machine readings of the page. The first is mostly right, the second can be poor. Both have misread words, figures and punctuation; lines can be missing or out of order.\n\n<reading1>\n{rd(W+f'draft/p-{p:03d}.txt').strip()}\n</reading1>\n\n<reading2>\n{rd(W+f'layer/p-{p:03d}.txt').strip()}\n</reading2>\n\n{near(p)}\n\nWrite the corrected page."}],system()))
    api.send(NAME+" a",R,.05)
def read_b():
    R=[]
    for p in P:
        if os.path.exists(A+f"b/p-{p:03d}.txt"): continue
        R.append(req(f"p-{p:03d}",[{"type":"text","text":f"Page {p}:"},api.picture(A+f"full/p{p:03d}.jpg"),{"type":"text","text":near(p)+"\n\nWrite out the page from the picture."}],system()))
    api.send(NAME+" b",R,.05)
def parts(t):
    g=lambda k:(re.search(rf"<{k}>\n?(.*?)\n?</{k}>",t,re.S) or [None,None])[1]; return g("page"),g("slips"),g("notes")
def get():
    B=api._load("batches.json")
    for w in o.which:
        n=f"{NAME} {w}"
        if not any(k==n or k.startswith(n+" #") for k in B): continue
        R=api.fetch(n,o.budget)
        if R is None: continue
        bad=[]
        for i,m in R.items():
            t=api.text(m)
            if m is None or m["stop_reason"]!="end_turn": bad.append((i,m and m["stop_reason"])); continue
            if w in "ab":
                a,b,c=parts(t)
                if a is None: bad.append((i,"no page")); continue
                wr(A+f"{w}/{i}.txt",a.strip()+"\n"); wr(A+f"{w}/{i}.slips",(b or "").strip()); wr(A+f"{w}/{i}.notes",(c or "").strip())
            elif w in "ce": wr(A+f"{w}/{i}.txt",t)
            else: a=parts(t)[0]; wr(A+f"key/{i}.txt",(a or t).strip()+"\n")
        if bad: print("to do again:",bad)
# ---- comparing
TOK=re.compile(r"^@[a-z]+|\[(?:Table|Map|Chart|Diagram):[^\]]*\]|\[\[(?:FIGURE|SUMMARY)[^\]]*(?:\][^\]]+)*\]\]|\[\[[A-Z ]+:?|\[\[\?|\]\]|\{\d+\w?\}|<<|>>|\n\s*\n|^#+ |^> |[^\W_]+(?:[.,'/:&-][^\W_]+)*|\.{2,}|--|[^\s\w]",re.M)
def toks(t):
    t=t.replace("“",'"').replace("”",'"').replace("‘","'").replace("’","'"); out=[]
    for m in TOK.finditer(t):
        x=m[0]; k="¶" if not x.strip() else re.match(r"\[\w+",x)[0].lower() if re.match(r"\[(?:Table|Map|Chart|Diagram):",x) else re.match(r"\[\[(FIGURE|SUMMARY)",x)[0] if x.startswith(("[[FIGURE","[[SUMMARY")) else x.strip().lower()
        out.append((k,m.start(),m.end()))
    return t,out
WORD=re.compile(r"[a-z0-9]")
def machine(p):
    out=[]
    for d in ("draft","layer"):
        t=rd(W+f"{d}/p-{p:03d}.txt").replace("’","'").replace("‘","'"); t=re.sub(r"(\w)-\s*\n\s*(\w)",r"\1\2",t); out.append(re.findall(r"[^\W_]+(?:[.,'/:&-][^\W_]+)*",t.lower()))
    return out
def compare():
    n=0; tot=0; sys.path.insert(0,os.path.dirname(HERE)); real=lambda w:True
    try:
        import lexicon; real=lambda w:bool(re.fullmatch(r"[\d.,/:-]+",w)) or lexicon.known(w) if hasattr(lexicon,"known") else True
    except (Exception,SystemExit): print("no dictionary (lexicon.py): every word on which both machines agree counts as a real one")
    for p in P:
        if not (os.path.exists(A+f"a/p-{p:03d}.txt") and os.path.exists(A+f"b/p-{p:03d}.txt")): print("not read twice:",p); continue
        a,ta=toks(rd(A+f"a/p-{p:03d}.txt").strip()); b,tb=toks(rd(A+f"b/p-{p:03d}.txt").strip()); I=[]; same=set()
        for op,i,j,x,y in difflib.SequenceMatcher(None,[k for k,_,_ in ta],[k for k,_,_ in tb],autojunk=False).get_opcodes():
            if op=="equal": same.update(range(i,j)); continue
            s,e=(ta[i][1],ta[j-1][2]) if j>i else (ta[i][1],)*2 if i<len(ta) else (len(a),)*2; u,v=(tb[x][1],tb[y-1][2]) if y>x else (tb[x][1],)*2 if x<len(tb) else (len(b),)*2
            I.append(dict(kind="two",i=i,j=j,s=s,e=e,a=a[s:e],b=b[u:v],lo=ta[i-1][2] if i else 0,hi=ta[j][1] if j<len(ta) else len(a),blo=tb[x-1][2] if x else 0,bhi=tb[y][1] if y<len(tb) else len(b)))
        w=[(k,s,e,q) for q,(k,s,e) in enumerate(ta) if WORD.search(k) and k[0] not in "[{"]; D=[]
        for m in machine(p): D.append({(i,j):" ".join(m[x:y]) for op,i,j,x,y in difflib.SequenceMatcher(None,[k[0] for k in w],m,autojunk=False).get_opcodes() if op=="replace" and j-i<=3 and y-x<=3})
        for k in sorted(set(D[0])&set(D[1])):
            i,j=k; r=D[0][k]
            if r==D[1][k] and "".join(z[0] for z in w[i:j])!=r.replace(" ","") and all(z[3] in same for z in w[i:j]) and all(real(q) for q in r.split()): I.append(dict(kind="machine",s=w[i][1],e=w[j-1][2],a=a[w[i][1]:w[j-1][2]],b=r))
        I.sort(key=lambda z:(z["s"],z["e"]))
        for q,z in enumerate(I,1): z["n"]=q; z["left"]=a[max(0,z["s"]-60):z["s"]]; z["right"]=a[z["e"]:z["e"]+50]
        os.makedirs(A+"diff",exist_ok=True); json.dump(I,open(A+f"diff/p-{p:03d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); n+=len(I); tot+=1
    print(tot,"pages,",n,"places to decide")
SYS_C="""You decide doubtful places on one typed page of the Pentagon Papers (1968 typescript, declassified in 2011). Two careful proofreaders wrote the page out independently of each other; at the numbered places they differ. At some places marked "machines" both readers agree, but two machine readings agree on something else. The text will be read aloud to a man who listens to every word.

Look at every numbered place in the picture (the page is given in two enlarged halves that overlap by a few lines), letter by letter, figure by figure, and say what is printed there. The picture is the authority: not sense, not grammar, not what you know. A typing error of 1968 stays as printed. The answer may be reader 1's, reader 2's, the machines' or a different reading.

How the readers write a page: a line that begins with `@head`, `@date`, `@sign`, `@note 5 |`, `@left`, `@hand` and the like is a part of a document's head or foot; ¶ means that a new paragraph begins there; `## `, `### `, `#### ` open headings of three levels (part or chapter, numbered section, lettered subsection); `> ` opens a paragraph of an indented quotation; `<<` and `>>` mark a paragraph that runs over from or to the neighbouring page; `{12}` is the reference mark of a footnote; ` | ` divides columns; `--` is a dash; words hyphenated only because the line ended are joined without the hyphen; page numbers, stamps and classification marks are left out.

Answer with one JSON line for each number and nothing else: {"n": 3, "printed": "stability"}. "printed" replaces exactly the words between the marks ⟦ and ⟧, in the same way of writing; use "¶" for a paragraph break; use "" when nothing belongs there."""
def show(I):
    f=lambda x:re.sub(r"\s*\n\s*\n\s*"," ¶ ",x).replace("\n"," "); L=[]
    for z in I:
        q=lambda x:json.dumps(re.sub(r"\n\s*\n","¶",x).strip(),ensure_ascii=False)
        L.append(f"{z['n']}. ... {f(z['left'])}⟦"+(f"reader 1: {q(z['a'])}, reader 2: {q(z['b'])}" if z["kind"]=="two" else f"both readers: {q(z['a'])}, machines: {q(z['b'])}")+f"⟧{f(z['right'])} ...")
    return "\n".join(L)
def read_c():
    R=[]; s=[{"type":"text","text":SYS_C,"cache_control":{"type":"ephemeral","ttl":"1h"}}]; k=0
    for p in P:
        f=A+f"diff/p-{p:03d}.json"
        if not os.path.exists(f) or os.path.exists(A+f"c/p-{p:03d}.txt"): continue
        I=json.load(open(f,encoding="utf-8"))
        if not I: continue
        k+=len(I); R.append(req(f"p-{p:03d}",[{"type":"text","text":f"Page {p}, top half:"},api.picture(A+f"zoom/p{p:03d}a.jpg"),{"type":"text","text":"Bottom half:"},api.picture(A+f"zoom/p{p:03d}b.jpg"),{"type":"text","text":"The places:\n\n"+show(I)}],s,12000))
    print(len(R),"pages,",k,"places"); R and api.send(NAME+" c",R,.05)
def apply():
    T=[]; N=[]; und=0; cnt=dict(first=0,second=0,third=0)
    for p in P:
        a,ta=toks(rd(A+f"a/p-{p:03d}.txt").strip()); b=toks(rd(A+f"b/p-{p:03d}.txt").strip())[0]; f=A+f"diff/p-{p:03d}.json"
        if not a: continue
        I=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else []; C={}
        for l in rd(A+f"c/p-{p:03d}.txt").splitlines():
            try: x=json.loads(l.strip().strip("`,")); C[int(x["n"])]=x["printed"]
            except Exception: pass
        nz=lambda x:re.sub(r"\s+"," ",re.sub(r"\n\s*\n"," ¶ ",x.replace("¶"," ¶ "))).strip()
        for z in reversed(I):
            if z["n"] not in C: und+=1; N.append(f"page {p}: no decision for {z['a']!r} / {z['b']!r}"); continue
            r=C[z["n"]]
            if nz(r)==nz(z["a"]): cnt["first"]+=1; continue
            if z["kind"]=="two" and nz(r)==nz(z["b"]): a=a[:z["lo"]]+b[z["blo"]:z["bhi"]]+a[z["hi"]:]; cnt["second"]+=1; continue
            cnt["third"]+=1; r=re.sub(r"\s*¶\s*","\n\n",r); L,Rr=a[:z["s"]],a[z["e"]:]
            if r and z["s"]==z["e"]: L=L.rstrip(" ")+(" " if re.match(r"[\w(\[\"$]",r) and L[-1:].strip() else ""); Rr=(" " if Rr[:1].isalnum() and not r.endswith("\n\n") else "")+Rr.lstrip(" ")
            if not r: L=L.rstrip(" "); Rr=Rr if Rr[:1] in ".,;:?!)\n" or not L else " "+Rr.lstrip(" ")
            N.append(f"page {p}: {z['a']!r} / {z['b']!r} decided as {C[z['n']]!r}: ...{(L[-40:]+'['+r+']'+Rr[:30])!r}"); a=L+r+Rr
        a=re.sub(r"\n{3,}","\n\n",a).strip()+"\n"; wr(A+f"clean/p-{p:03d}.txt",a); seen=set()
        for w in "ab":
            for l in rd(A+f"{w}/p-{p:03d}.slips").splitlines():
                try: x=json.loads(l)
                except Exception: continue
                if x.get("printed") and x["printed"]!=x.get("meant") and x["printed"] not in seen: seen.add(x["printed"]); T.append(dict(page=p,**{k:x.get(k,"") for k in ("printed","meant","context")},there=x["printed"] in a,by=w))
        for w in "ab":
            t=rd(A+f"{w}/p-{p:03d}.notes").strip()
            if t and t.lower() not in ("nothing","none","none.","nothing."): N.append(f"page {p}, reader {'12'['ab'.index(w)]}: {t}")
    wr(A+"clean/typos.jsonl","".join(json.dumps(x,ensure_ascii=False)+"\n" for x in T)); wr(A+"clean/notes.txt","\n".join(N)+"\n")
    print(len(os.listdir(A+"clean"))-2,"pages;",cnt,"; undecided",und,";",len(T),"slips,",sum(not x["there"] for x in T),"of them not found in the page")
def blind():
    from PIL import Image
    f=A+"audit pages.json"
    if not os.path.exists(f):
        big=[p for p in P if len(re.findall(r"\w+",rd(W+f"draft/p-{p:03d}.txt")))>120]; json.dump(sorted(random.Random(o.seed).sample(big,min(o.n,len(big)))),open(f,"w"))
    D=json.load(open(f)); os.makedirs(A+"strip",exist_ok=True); R=[]; t=rd(os.path.join(HERE,"BLIND.md"))
    for p in D:
        c=picture(p); w,h=c.size; c=c.crop((int(w*.04),int(h*.03),int(w*.97),int(h*.98))); n=c.height; k=[]
        for i in range(3):
            q=c.crop((0,max(0,n*i//3-110),c.width,min(n,n*(i+1)//3+110))); q=fit(q); g=A+f"strip/p{p:03d}{'abc'[i]}.jpg"; q.save(g,quality=o.quality); k+=[{"type":"text","text":("Top","Middle","Bottom")[i]+" third:"},api.picture(g)]
        R.append(req(f"p-{p:03d}",k+[{"type":"text","text":"Write out the page."}],[{"type":"text","text":t}]))
    print(D); api.send(NAME+" d",R,.08)
SYS_E="""You settle places on one typed page of the Pentagon Papers (1968 typescript, declassified in 2011). The page has been proofread against its picture; then a careful reader who saw only the text marked the numbered places, because something seems wrong there. The text will be read aloud to a man who listens to every word.

Look at every numbered place in the picture (the page is given in two enlarged halves that overlap by a few lines), letter by letter, figure by figure, and answer with one JSON line for each number and nothing else:
{"n": 3, "stands": "the words at that place exactly as printed", "verdict": "slip", "text": "...", "why": "in a few words"}

The verdicts:
- "misread": our text differs from the page. "text" is what is printed.
- "slip": our text is what the page has, and it is plainly a mistake of the typist that a careful editor corrects without asking, because the sentence leaves only one possible correction: a wrong or missing letter, a look-alike word ("members" for "numbers"), a doubled or a missing small word. "text" is the corrected wording.
- "form": the words are right, but in our text a paragraph, heading, quotation or leftover is set wrongly (two paragraphs run together, a heading inside a paragraph, a stamp or page heading in the text). "text" is how it should stand, "" to leave the words out.
- "keep": it stands so on the page and stays. The reader's objection is not certain, or a correction would change a statement, a figure, a date or a name of the authors, or more than one correction is possible. "text" is "".

"text" replaces exactly the words between the marks ⟦ and ⟧, in the same way of writing; ¶ means that a new paragraph begins there. A figure, date or name is corrected only when this page itself shows the right one; "why" then says where. The reader's suggestion is only a guess: never follow it without looking.

How the pages are written: a line that begins with `@head`, `@date`, `@sign`, `@note 5 |`, `@left` and the like is a part of a document's head or foot; `## `, `### `, `#### ` open headings; `> ` opens a paragraph of an indented quotation; `<<` and `>>` mark a paragraph that runs over from or to the neighbouring page; `{12}` is the mark of a footnote; words in square brackets such as [Table: ...] are our own description of what cannot be read aloud."""
def doubts():
    D=json.load(open(A+"doubts.json",encoding="utf-8")); R=[]; s=[{"type":"text","text":SYS_E,"cache_control":{"type":"ephemeral","ttl":"1h"}}]; k=0; os.makedirs(A+"zoom",exist_ok=True); os.makedirs(A+"full",exist_ok=True); os.makedirs(W+"img",exist_ok=True); todo=[int(p) for p in D if not os.path.exists(A+f"e/p-{int(p):03d}.txt")]
    from multiprocessing import Pool
    with Pool(os.cpu_count()) as x: n=sum(x.imap_unordered(cut,todo))
    if n<len(todo): print(NAME,n,"of",len(todo),"pages have their pictures (run again)"); return
    for p in sorted(todo):
        I=D[str(p)]["places"]; F=D[str(p)].get("fixed") or []; k+=len(I); L=("Corrected in our text already: "+"; ".join(f"{x} -> {y}" for x,y in F)+"\n\n" if F else "")+"\n".join(f"{z['n']}. ... {z['left']}⟦{z['text']}⟧{z['right']} ...\n   The reader: {z['why']}"+(f" Perhaps: {z['likely']}" if z.get("likely") else "") for z in I).replace("\n\n"," ¶ ")
        R.append(req(f"p-{p:03d}",[{"type":"text","text":f"Page {p}, top half:"},api.picture(A+f"zoom/p{p:03d}a.jpg"),{"type":"text","text":"Bottom half:"},api.picture(A+f"zoom/p{p:03d}b.jpg"),{"type":"text","text":"The places:\n\n"+L}],s,12000))
    print(len(R),"pages,",k,"places"); R and api.send(NAME+" e",R,.03)
dict(pics=pics,a=read_a,b=read_b,get=get,compare=compare,c=read_c,apply=apply,d=blind,e=doubts)[o.step]()
