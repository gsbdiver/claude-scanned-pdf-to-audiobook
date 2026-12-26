"""mkbook.py VOL : pages + plan answers -> workspace for join3.py -> book"""
import sys,re,json,subprocess,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: books.py, decide.py
from pathlib import Path
from vdocs import *; from plan_req import docs,slipped,ask
import efix
JOIN=os.path.join(HERE,"join_docs.py")
def plans(v):
    A={}
    for l in open("answers/text plan.jsonl",encoding="utf-8"):
        x=json.loads(l); w,k=x["custom_id"].split("__")
        if w!=v: continue
        r=x["result"]
        if r["type"]!="succeeded": print("no plan for",v,k,r["type"]); continue
        t="".join(b.get("text","") for b in r["message"]["content"]); i,j=t.find("{"),t.rfind("}")
        try: A[int(k)]=json.loads(t[i:j+1])
        except Exception as e: print("plan not readable",v,k,e,r["message"]["stop_reason"])
    return A
from books import CFGV
MONTH="January February March April May June July August September October November December".split()
exec(open("decide.py",encoding="utf-8").read())
def build(v,quiet=False):
    C=CFGV[v]; D=DEC.get(v,{}); S=slips(v); A=plans(v); W=Path(f"ws/{v}"); (W/"clean").mkdir(parents=True,exist_ok=True); O=Path(f"out/{C['id']}"); O.mkdir(parents=True,exist_ok=True)
    for f in (W/"clean").glob("*"): f.unlink()
    F=efix.fixes(v,D.get("own",{})); lost=[]; T={}; log=[]; msgs=[]; R=docs(v)
    if D.get("pages"):
        R=[(k,e,[p for p in D["pages"].get(k,P) if (V/v/"api/clean"/f"p-{p:03d}.txt").exists()]) for k,e,P in R]
    if D.get("swap"):
        for x,y in D["swap"]:
            for q in ("parts","date","notes","inside","start"): A[x][q],A[y][q]=A[y].get(q),A[x].get(q)
    for k,e,P in R:
        for n in P:
            t=slipped(v,n,S)
            for x in S.get(n,[]): log.append((n,x["printed"],x["meant"]))
            t=efix.put(t,F.get(n,[]),n,lost)
            for left,old,right,new,vd,why in F.get(n,[]): log.append((n,old,new.replace("\n\n"," ¶ ")+("" if vd!="misread" else "  (misread before)")))
            T[n]=re.sub(r"\n{3,}","\n\n",re.sub(r"(?m)^(?:@|\[\s*\]|>)\s*$","",t))
    for n,a,b in D.get("fix",[]):
        if T[n].count(a)!=1: msgs.append(f"own fix: found {T[n].count(a)} times on page {n}: {a[:70]!r}"); continue
        T[n]=T[n].replace(a,b)
    def ed(n,x,y,c=1):
        if T[n].count(x)!=c: msgs.append(f"own change: found {T[n].count(x)} times on page {n}: {x[:80]!r}"); return
        T[n]=T[n].replace(x,y)
    if D.get("pre"): D["pre"](T,ed)
    for (n,w),t in D.get("lev",{}).items():
        L=T[n].split("\n"); H=[i for i,l in enumerate(L) if re.match(r"@(sub|line) ",l) and l.split(" ",1)[1].startswith(w)]
        if len(H)!=1: msgs.append(f"level: found {len(H)} times on page {n}: {w}"); continue
        x=L[H[0]].split(" ",1)[1]; L[H[0]]=f"@{t} "+(x.rstrip(".") if t=="sub" else x if re.search(r"[.:?]$",x) else x+"."); T[n]="\n".join(L)
    for x in lost: msgs.append(f"settled place not found: {x}")
    parts=[]; notes={}; heads={}; cur=None; rem=[]
    for k,e,P in R:
        a=A.get(k)
        if not a: msgs.append(f"no plan for document {k}"); a={"parts":[],"notes":[],"inside":[],"start":[],"cut":"","date":""}
        a=json.loads(json.dumps(a)); a.update(D.get("plan",{}).get(k,{}))
        a["parts"]=[dict(q,**D.get("at",{}).get(q["at"],{})) for q in a["parts"] if D.get("at",{}).get(q["at"],{}).get("kind")!="none"]+[dict(q) for q in D.get("more",{}).get(k,[])]
        # parts that are only the head of a further page or section
        for q in a["parts"]:
            if q.get("kind")=="same":
                n,i=map(int,q["at"].split(".")); L=T[n].split("\n"); c=0; j=None
                for z,l in enumerate(L):
                    if l.startswith("@new"):
                        c+=1
                        if c==i: j=z; break
                if j is None: msgs.append(f"document {k}: no @new at {q['at']}"); continue
                L[j]="@left [head of a further page]"; z=j+1
                while z<len(L) and (not L[z].strip() or re.match(r"@(head|date|class|num|route|left)\b",L[z])):
                    L[z]=re.sub(r"^@(head|date|class|num|route)\b","@left",L[z]); z+=1
                T[n]="\n".join(L)
                if i==1:                                   # the signature under the section before is not the end of the document
                    b=[y for y in P if y<n]
                    if b:
                        L=T[b[-1]].split("\n"); z=len(L)-1
                        while z>=0 and (not L[z].strip() or L[z].startswith("@")):
                            L[z]=re.sub(r"^@sign\b","@left",L[z]); z-=1
                        T[b[-1]]="\n".join(L)
        for q in a.get("start") or []:
            n=int(q["page"]); L=T[n].split("\n"); w=re.sub(r"\W+","",q["line"])[:40].lower(); H=[z for z,l in enumerate(L) if re.sub(r"\W+","",l).lower().startswith(w) or re.sub(r"\W+","",re.sub(r"^@\w+\s*","",l)).lower().startswith(w)]
            if not H: msgs.append(f"document {k}: start line not found on page {n}: {q['line'][:60]}"); continue
            c=1+sum(l.startswith("@new") for l in L[:H[0]]); L.insert(H[0],"@new"); T[n]="\n".join(L)
            for p in a["parts"]:                       # later @new of the same page count one up
                m,i=map(int,p["at"].split("."))
                if m==n and i>=c: p["at"]=f"{m}.{i+1}"
            a["parts"].append({"at":f"{n}.{c}","kind":"part","h":q["h"],"lead":q.get("lead","")})
        a["parts"].sort(key=lambda p:tuple(map(int,p["at"].split("."))))
        for x in a.get("inside") or []:
            n=int(x["page"]); l=x["line"].strip(); m=re.match(r"@(\w+)\s*(.*)",l); tag,body=(m[1],m[2].strip()) if m else ("head",l)
            if tag=="num" or not x.get("text"): T[n]="\n".join(re.sub(r"^@(head|date|class|num)\b","@left",z) if z.strip()==l else z for z in T[n].split("\n"))
            else: heads.setdefault(str(n),{})[body]=x["text"]
        for x in a.get("notes") or []: notes[x["at"]]={"keep":"keep","drop":"drop","lead":"lead"}.get(x["do"],x.get("text") or "keep")
        d=a.get("date") or ""; m=re.match(r"(19\d\d)(?:-(\d\d))?",d)
        if m:
            key=(int(m[1]),int(m[2] or 1)); lab=f"{MONTH[key[1]-1]} {key[0]}" if C["by"]=="month" else str(key[0]); ck=key if C["by"]=="month" else (key[0],0)
            if cur is None or ck>cur: cur=ck; parts.append({"h":f"## {lab}"})
        E=e
        for x,y in a.get("sumfix") or []:
            if E.count(x)==1: E=E.replace(x,y); log.append((0,f"list of documents, {k}: "+x,y))
            else: msgs.append(f"document {k}: sumfix not found: {x!r}")
        cut=a.get("cut") or ""
        if cut and not E.rstrip().endswith(cut.strip()):
            c2=re.sub(r"\W+","",cut).lower(); i=len(E)
            while i>0 and len(re.sub(r"\W+","",E[i:]))<len(c2): i-=1
            if re.sub(r"\W+","",E[i:]).lower()==c2: cut=E[i:]
            else: msgs.append(f"document {k}: source line is not the end of the entry: {cut[:80]!r}"); cut=""
        s=E.rstrip(); s=s[:len(s)-len(cut.strip())].rstrip() if cut else s; s=D.get("sum",{}).get(k,s); s+="" if not s or re.search(r"[.?!)\"]$",s) else "."
        for i,q in enumerate(a["parts"]):
            if q.get("kind")=="same": continue
            doc=q.get("kind")=="document"; h=re.sub(r"\s+"," ",q.get("h") or "").strip().rstrip("."); it={"h":(f"### Document {k}. " if doc else "#### ")+h,"at":q["at"],"also":str(k)}
            if q.get("lead"): it["lead"]=q["lead"].strip()
            if q.get("before"): it["before"]=q["before"].strip()
            if doc: it.update(sum=str(k),cut=cut,sumtext=s)
            parts.append(it)
        rem+=[f"{k}: {r}" for r in a.get("remarks") or []]
    for n,t in T.items(): (W/"clean"/f"p-{n:03d}.txt").write_text(t.strip()+"\n",encoding="utf-8")
    B={"title":C["title"],"intro":D.get("intro","INTRO"),"body":",".join(str(n) for n in T),"contents":"","ct":" ".join(e for _,e,_ in R),"omit":"[Omission.]","parts":parts,"notes":{**notes,**D.get("notes",{})},"heads":heads,"signs":D.get("signs",{}),"fixes":{},"skip":[],"everywhere":EVERY+D.get("every",[])}
    json.dump(B,open(O/"book.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    r=subprocess.run([sys.executable,JOIN,str(W),str(O/"book.json"),str(O/"book.md"),"--log-dir",str(O)],capture_output=True,text=True)
    (O/"typing slips corrected.txt").write_text("\n".join(f"p. {n}: {x!r} -> {y!r}" for n,x,y in sorted(set(log)))+"\n",encoding="utf-8"); (O/"remarks.txt").write_text("\n".join(rem)+"\n",encoding="utf-8")
    return r.stdout+r.stderr,msgs,rem
if __name__=="__main__":
    for v in sys.argv[1:]:
        o,m,rem=build(v); print("=====",v); print("\n".join(m)); print(o[-9000:])
