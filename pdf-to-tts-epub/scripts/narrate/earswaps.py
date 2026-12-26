#!/usr/bin/env python3
"""earswaps.py SECTIONS_DIR SWAPS.py [SWAPS.py ...] [--write]  -> changes of wording for the ear, put into the sections that are recorded (never into the book)
A SWAPS file holds lines E("section", "old", "new", "why"); "section" is the file name without .md. Each "old" must stand exactly once in its section; those that do not are listed, with
the nearest place. Without --write nothing is changed. Second readers write such files (references/second-reader-brief.md); your own swaps go into one of your own, so that the
sections can be made again from the book at any time and every departure from the print stays on record."""
import ast, difflib, os, sys
A=[a for a in sys.argv[1:] if a!="--write"]; W="--write" in sys.argv; D=A[0]; text={}; bad=n=0; changed=set()
for f in A[1:]:
    for node in ast.parse(open(f,encoding="utf-8").read()).body:                                                     # the file is read, not run
        c=node.value if isinstance(node,ast.Expr) else None
        if not (isinstance(c,ast.Call) and getattr(c.func,"id","")=="E"): continue
        try: s,old,new=[ast.literal_eval(x) for x in c.args[:3]]
        except ValueError: bad+=1; print("NOT PLAIN TEXT",f,"line",node.lineno); continue
        s=s.removesuffix(".md"); p=os.path.join(D,s+".md"); n+=1
        if s not in text:
            if not os.path.exists(p): bad+=1; print("NO SECTION",s,"|",f,"line",node.lineno); continue
            text[s]=open(p,encoding="utf-8").read()
        k=text[s].count(old)
        if k==1 and old!=new: text[s]=text[s].replace(old,new); changed.add(s); continue
        bad+=1; near=""
        if k==0:
            m=difflib.SequenceMatcher(None,text[s],old,autojunk=False).find_longest_match(0,len(text[s]),0,len(old)); near=" | nearest: "+text[s][max(0,m.a-m.b):m.a-m.b+len(old)+15].replace("\n","/")
        print("NOTHING TO CHANGE" if old==new else f"STANDS {k} TIMES",s,"|",old[:90].replace("\n","/"),near,"|",os.path.basename(f),"line",node.lineno)
print(n,"swaps,",bad,"to mend"+("" if W else ", nothing written"))
if W:
    for s in sorted(changed): open(os.path.join(D,s+".md"),"w",encoding="utf-8").write(text[s])
    print("written:",len(changed),"sections")
sys.exit(1 if bad else 0)
