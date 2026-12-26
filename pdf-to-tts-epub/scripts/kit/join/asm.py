"""asm.py: blocks of joined pages -> book.md. Shared by all volumes that came back from another agent."""
import re
MON="January|February|March|April|May|June|July|August|September|October|November|December"
SMALL={"of","the","and","in","on","to","for","a","an","by","from","at","with","or","as","vs."}
KEEP={"US","U.S.","DRV","NVN","GVN","SVN","NLF","UN","U.N.","SEATO","NATO","DMZ","MAAG","CIA","JCS","ICC","NSC","II","III","IV","VI","VII","VIII","IX","XI","XII","XIII","U.K.","USSR","ANZUS","OSS","DRVN","EDC","POL","MAP","NSAM","CPSVN","MACV","COMUSMACV","CINCPAC","RVNAF","ARVN","FY","CIP","JCSM","DOD","USMC","USAF","NLF","VC","CORDS","OCO","RD","ISA","MAF","MEB","FMFPAC","RSM","AID","USOM","CINCPAC'S","MACV'S","JCS'S","NVA","TET","II(A)","II(AR)","IIA(R)","PF","RF","CIDG","SVN'S","RVN","RVN'S","RF/PF","RVNAF'S","CIA/DIA","SEA","NVN'S","GVN'S","U.S.-V","ISA'S"}
def title(s):
    """a heading in capitals -> capitals and small letters; other headings stay as they are"""
    if sum(c.isupper() for c in s)<0.75*sum(c.isalpha() for c in s): return s
    W=s.split(" "); out=[]
    for i,w in enumerate(W):
        core=w.strip("\"'(),.:;-")
        if core in KEEP or re.fullmatch(r"(?:[A-Z]\.){2,}",core+"." if not core.endswith(".") else core) or re.fullmatch(r"[IVX]+\.|[A-Z]\.",w): out.append(w); continue
        if core.lower() in SMALL and i and not (W[i-1].endswith((":","--","-",".")) and not re.fullmatch(r"\W*(?:[A-Z]\.){2,}",W[i-1])): out.append(w.lower()); continue
        out.append("-".join(x if x.strip("\"'(),.:;") in KEEP else re.sub(r"[A-Z][A-Z'’]*",lambda m:m[0][0]+m[0][1:].lower(),x) for x in w.split("-")))
    return " ".join(out)
def signer(s):
    m=re.match(r"([^(]*?)\s*(?:\((?:D|d)rafted by (.*)\))?$",s.strip()); n=(m[1] if m else s).strip(); d=m[2] if m else None
    n=" ".join(w.capitalize() if w.isupper() and len(w)>2 else w for w in n.split())
    return (n+" " if n else "")+(f"(Drafted by {d})" if d else "") if d else n
def merge_heads(L):
    """a heading that repeats the one above it with the same level (a new sheet of the same document) goes; headings are compared without 'continued'"""
    out=[]; last={}
    for p,b in L:
        m=re.match(r"(#+) (.*)",b)
        if m:
            k=re.sub(r"\W+","",re.sub(r"(?i)\(?cont(?:inued|'d|d)?\.?\)?$","",m[2])).lower(); n=len(m[1])
            if n<=2 and last.get(n)==k: continue
            last={a:v for a,v in last.items() if a<n}; last[n]=k
        out.append((p,b))
    return out
def write(L,path,head):
    L=[(p,"---" if re.fullmatch(r"(?:> )?\*(?: ?\*)+",b) else b) for p,b in L]
    s=head.strip()+"\n\n"+"\n\n".join(b for _,b in L)+"\n"
    open(path,"w",encoding="utf-8").write(s); w=len(re.findall(r"\w+",s)); print(path,w,"words,",sum(b.startswith("## ") for _,b in L),"parts"); return s
CITE=re.compile(r"""\(\s*(?:TOP\ )?SECRET[^()]*\)|\((?:CONFIDENTIAL|SECRET|TOP\ SECRET|UNC|S|C)\)""",re.X)
def take_notes(L,is_head):
    """splits L into body and notes. is_head(b) is true for the heading of a notes section, which belongs to the part above it.
    -> body blocks [(p,b,sec)], notes {sec:{n:[paragraphs]}}"""
    body=[]; N={}; sec=None; inn=False; k=None; pend=[]
    for p,b in L:
        if b.startswith("#"):
            if is_head(b):
                inn=True; sec=re.sub(r"[#\s]*FOOTNOTES(?! \d).*$","",b.strip("# ")).strip(); N[sec]={}; k=None
                body=[(q,c,s if s is not None else sec) for q,c,s in body]; continue
            inn=False
        if inn:
            m=re.match(r"(\d+[a-z]?|[a-z])[./)]\s+(.*)",b,re.S)
            if m and (not m[1].isdigit() or k is None or not k.isdigit() or int(m[1])==int(k)+1 or int(re.match(r"\d+",m[1])[0])>int(re.match(r"\d+",k)[0])): k=m[1]; N[sec][k]=[m[2]]
            elif k: N[sec][k].append(b)
            else: print("  note text without a number",p,b[:80])
        else: body.append((p,b,None))
    return body,N
def place_notes(body,N,pick,label="Note"):
    """pick {sec:{n: True | text | (cuts...)}}: a list of strings to cut from the note, or its whole new text"""
    out=[]; used=set()
    for p,b,sec in body:
        ms=re.findall(r"\{(\d+[a-z]?|[a-z*]+)\}",b)
        t=re.sub(r"\s*\{(?:\d+[a-z]?|[a-z*]+)\}","",b); t=re.sub(r"[ \t]{2,}"," ",t); out.append((p,t))
        for n in ms:
            v=pick.get(sec,{}).get(n)
            if v is None: continue
            if n not in N.get(sec,{}) and not isinstance(v,str): print("  no note",sec,n); continue
            if isinstance(v,str): x=[v]
            else:
                x=list(N[sec][n])
                if v is not True:
                    for c in v:
                        hit=[i for i,q in enumerate(x) if c in q]
                        if not hit: print("  cut not found",sec,n,c[:60]); continue
                        x[hit[0]]=x[hit[0]].replace(c,"")
                x=[re.sub(r"\s{2,}"," ",q).strip() for q in x if q.strip()]
            used.add((sec,n))
            for i,q in enumerate(x):
                w=label+(", continued" if i else ""); out.append((p,f"[{w}: {q}]"))
    for s in pick:
        for n in pick[s]:
            if (s,n) not in used: print("  note never placed",s,n)
    return out
NAMES={n.lower():n for n in "Vietnam Viet Nam France French Japan Japanese China Indochina Indo Chinese Hanoi Saigon British Indian Atlantic Charter Allies Allied Nations Vietnamese Baodai Bao Dai August March Attlee Stalin Truman Tchang Kai Shek American DRVN DRV US U.S. NLF GVN SVN Democratic Republic Far East Advisory Commission Excellency Premier Generalissimo United States Byrnes Stettinius J.F. Dulles Yalta San Francisco Potsdam President Hanoi Ho Chi Minh Mr. Mr MM January February April May June July September October November December Hue Annam Tonkin Cochinchina Great Britain Union Socialist Sovietic Republics".split()}
def decap(t,keep_low=("may","march","charter","union","indian","premier","east","far","president","republic","democratic","commission","advisory","socialist","allied","nations")):
    """typed all in capitals -> ordinary letters; words of keep_low get a capital only where phrases() below says so"""
    s=t.lower()
    def w(m):
        x=m[0]
        return NAMES[x] if x in NAMES and x not in keep_low else x
    s=re.sub(r"[a-z][a-z.]*[a-z]|[a-z]\.[a-z]\.|[a-z]",w,s)
    for a in ("Advisory Commission","Far East","Atlantic Charter","Allied Nations","United Nations","Democratic Republic","Premier Attlee","Premier Stalin","British Indian","Mr President","Great Britain","United States"): s=re.sub(re.escape(a),a,s,flags=re.I)
    s=re.sub(r"(^|[.?!:]\s+|\bstop\s+(?=[a-z]))([a-z])",lambda m:m[1]+m[2].upper(),s); s=re.sub(r"(^>? ?\W*)([a-z])",lambda m:m[1]+m[2].upper(),s,count=1); s=re.sub(r"\bi\b","I",s)
    return s
