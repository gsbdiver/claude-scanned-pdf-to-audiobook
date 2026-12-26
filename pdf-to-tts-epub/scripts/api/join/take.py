"""take.py : the answers to the text requests -> caps.json, notes_decided.json, reads.json (keeps what is there for other volumes)"""
import json,re,sys,glob
def answers(f):
    for l in open(f,encoding="utf-8"):
        x=json.loads(l); r=x["result"]
        if r["type"]!="succeeded": print("FAILED",x["custom_id"],r["type"]); continue
        m=r["message"]
        if m["stop_reason"]!="end_turn": print("cut off:",x["custom_id"],m["stop_reason"])
        yield x["custom_id"],"".join(b.get("text","") for b in m["content"] if b["type"]=="text")
def lines(t,i):
    for l in t.split("\n"):
        l=l.strip().strip("`,")
        if l.startswith("{") and l!="{}":
            try: yield json.loads(l)
            except Exception: print("not readable",i,l[:160])
C=json.load(open("caps.json")); K=json.load(open("notes_decided.json")); R=json.load(open("reads.json"))
for f in sys.argv[1:]:
    n=0
    if "notes" in f:
        new={}
        for i,t in answers(f):
            v,sec,k=i.split("__")
            for x in lines(t,i): new.setdefault(v,{}).setdefault(sec,{})[str(x["n"])]=x; n+=1
        for v,q in new.items(): K[v]=q; print(v,{s:(len(d),sum(1 for x in d.values() if x["read"])) for s,d in q.items()})
    elif "caps" in f:
        new={}
        for i,t in answers(f):
            for x in lines(t,i): new.setdefault(i.split("__")[0],{})[str(x["id"])]=x["text"]; n+=1
        C.update(new); print({v:len(q) for v,q in new.items()})
    else:
        new={}; seen=set()
        for i,t in answers(f):
            v=i.split("__")[0]; L=json.load(open(f"L {v}.json")); new.setdefault(v,[])
            for x in lines(t,i):
                if (v,x["id"],x["text"]) in seen: continue
                seen.add((v,x["id"],x["text"])); new[v].append(dict(page=L[int(x["id"])][0],id=int(x["id"]),text=x["text"],why=x.get("why",""),likely=x.get("likely",""))); n+=1
        R.update(new); print({v:len(q) for v,q in new.items()})
    print(f.split("/")[-1],n)
for n,o in (("caps.json",C),("notes_decided.json",K),("reads.json",R)): json.dump(o,open(n,"w",encoding="utf-8"),ensure_ascii=False,indent=0)
