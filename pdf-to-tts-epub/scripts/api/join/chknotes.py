"""chknotes.py VOL ... : are the chosen footnotes the notes' own words, in their order? prints every note that is read"""
import json,re,sys
K=json.load(open("notes_decided.json")); W=lambda s:re.findall(r"[^\W_]+(?:['’][^\W_]+)*",s)
for v in sys.argv[1:]:
    N=json.load(open(f"N {v}.json")); names={re.sub(r'[^0-9A-Za-z]+','-',s):s for s in N}
    for sec,q in sorted(K[v].items()):
        for n,j in sorted(q.items(),key=lambda x:(len(x[0]),x[0])):
            if not j["read"]: continue
            src=" // ".join(N[names[sec]][n]); a=W(src); b=W(re.sub(r"\[[^\]]*\]"," ",j["text"])); k=0; bad=[]
            for w in b:
                try: k=a.index(w,k)+1
                except ValueError: bad.append(w)
            print(f"{v} {sec[-1]}/{n}{'  !!! not in the note: '+' '.join(bad) if bad else ''}\n   READ: {j['text']}" + (f"\n   NOTE: {src}" if bad or len(a)-len(b)>0 and len(src)<700 else ""))
