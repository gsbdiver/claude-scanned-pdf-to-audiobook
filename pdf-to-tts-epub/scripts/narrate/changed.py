"""changed.py OLD.json NEW.json -> the phrases whose words or pauses change, old beside new; and how many change in sound only"""
import json,sys,difflib,re
A,B=[dict(json.load(open(p,encoding="utf-8"))) for p in sys.argv[1:3]]; n=s=0; tot=0; new=0
old={e[1] for ev in A.values() for e in ev if e[0]=="p"}
for k in B:
    A.setdefault(k,[])
    a=[e for e in A[k] if e[0]=="p"]; b=[e for e in B[k] if e[0]=="p"]; tot+=len(b); new+=sum(e[1] not in old for e in b)
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[e[1] for e in a],[e[1] for e in b],autojunk=False).get_opcodes():
        if op=="equal": continue
        x=" / ".join(e[2] or "+" for e in a[i1:i2]); y=" / ".join(e[2] or "+" for e in b[j1:j2]); n+=1
        if x==y: 
            s+=1
            # show where the sound differs
            u=" ".join(e[1] for e in a[i1:i2]).split(); v=" ".join(e[1] for e in b[j1:j2]).split(); d=[(" ".join(u[p:q])," ".join(v[r:t])) for o,p,q,r,t in difflib.SequenceMatcher(None,u,v,autojunk=False).get_opcodes() if o!="equal"]; print(k,"SOUND",d[:3],"in:",x[:60])
            continue
        u=x.split(); v=y.split(); d=[(" ".join(u[max(0,p-3):q+2])," ".join(v[max(0,r-3):t+2])) for o,p,q,r,t in difflib.SequenceMatcher(None,u,v,autojunk=False).get_opcodes() if o!="equal"]; print(k,"WORDS",d[:4])
print(tot,"phrases;",n,"places change,",s,"in sound only;",new,"phrases to record,",round(sum(len(e[1]) for ev in B.values() for e in ev if e[0]=="p" and e[1] not in old)/860,1),"min")
