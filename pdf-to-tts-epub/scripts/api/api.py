"""api.py -- the Message Batches API (half price) with nothing but Python's own library.

The key is read from the file named in ANTHROPIC_KEY_FILE (anything that looks like sk-ant-... in it); it is never printed.
Every batch is remembered in batches.json and every answer's cost in cost.json, both in the working folder. Nothing is sent when the
money spent so far plus the estimate would pass the limit in API_CAP (dollars; default 20).

    import api
    api.send("IV-A-2 A", [{"custom_id": "p-017", "params": {...}}, ...], guess=0.05)     guess: dollars for one request
    R = api.fetch("IV-A-2 A", budget=540)        {"p-017": message or None}; None as a whole while it is still running

With API_FOLDER set, nothing is sent from here: the requests are written into that folder ("to send/NAME.json" and NAME.cost), a small program that
the user starts on his own computer (runner.command) sends them and fetches the answers ("answers/NAME.jsonl"). The Claude API refuses keys of
another organization that come out of a cloud sandbox (403, "Access restricted by network policy", since December 2026).
"""
import json,os,re,sys,time,urllib.request,urllib.error
MODEL="claude-opus-5-6"; BASE="https://api.anthropic.com/v1/"
PRICE=dict(input=2.0,output=10.0,write5=2.5,write1h=4.0,read=0.2)                    # dollars a million tokens in a batch, Opus 5.6, December 2026
def _key():
    f=os.environ.get("ANTHROPIC_KEY_FILE",""); m=re.search(r"sk-ant-[\w-]{20,}",open(f,encoding="utf-8",errors="replace").read()) if f and os.path.exists(f) else None
    if not m: sys.exit("no key: set ANTHROPIC_KEY_FILE to a file that holds it")
    return m[0]
def call(method,url,body=None,tries=6):
    d=None if body is None else json.dumps(body).encode()
    for i in range(tries):
        q=urllib.request.Request(url if url.startswith("http") else BASE+url,data=d,method=method,headers={"x-api-key":_key(),"anthropic-version":"2023-06-01","content-type":"application/json"})
        try: return urllib.request.urlopen(q,timeout=600).read()
        except urllib.error.HTTPError as e:
            t=e.read().decode(errors="replace")[:600]
            if e.code in (408,409,429,500,502,503,504,529) and i<tries-1: time.sleep(min(60,5*2**i)); continue
            raise SystemExit(f"{e.code} from the API: {t}")
        except (urllib.error.URLError,TimeoutError,ConnectionError) as e:
            if i==tries-1: raise SystemExit(f"no answer from the API: {e}")
            time.sleep(min(60,5*2**i))
FOLDER=os.environ.get("API_FOLDER")
def _load(f): return json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
def _save(f,x): json.dump(x,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
def spent(): return round(sum(v["dollars"] for v in _load("cost.json").values()),4)
def pending(): return round(sum(b["guess"] for b in _load("batches.json").values() if not b.get("done")),4)
def send(name,reqs,guess,limit=100_000_000):
    B=_load("batches.json"); cap=float(os.environ.get("API_CAP","20"))
    if any(k==name or k.startswith(name+" #") for k in B): print(name,"was sent before"); return
    need=len(reqs)*guess
    if spent()+pending()+need>cap: sys.exit(f"{name}: about ${need:.2f} more would pass the limit of ${cap:.2f} (spent ${spent():.2f}, on the way ${pending():.2f}); nothing sent")
    P=[[]]; n=0
    for r in reqs:
        k=len(json.dumps(r))
        if n+k>limit: P.append([]); n=0
        P[-1].append(r); n+=k
    if FOLDER:
        os.makedirs(FOLDER+"/to send",exist_ok=True)
        for i,x in enumerate(P):
            k=name+(f" #{i+1}" if len(P)>1 else ""); g=f"{FOLDER}/to send/{k}"; B[k]=dict(n=len(x),guess=round(len(x)*guess,3),sent=time.strftime("%F %T")); open(g+".cost","w").write(f"{len(x)*guess:.2f}\n")
            json.dump({"requests":x},open(g+".part","w"),separators=(",",":")); os.replace(g+".part",g+".json"); _save("batches.json",B); print("ready to send:",k,len(x),"requests,",round(os.path.getsize(g+".json")/1e6),"MB, about $%.2f"%(len(x)*guess))
        return
    for i,x in enumerate(P):
        a=json.loads(call("POST","messages/batches",{"requests":x})); B[name+(f" #{i+1}" if len(P)>1 else "")]=dict(id=a["id"],n=len(x),guess=round(len(x)*guess,3),sent=time.strftime("%F %T")); _save("batches.json",B); print("sent",name,len(x),"requests",a["id"])
def cost(u):
    c=u.get("cache_creation") or {}; w5=c.get("ephemeral_5m_input_tokens",u.get("cache_creation_input_tokens",0) or 0); w1=c.get("ephemeral_1h_input_tokens",0) or 0
    return (u["input_tokens"]*PRICE["input"]+u["output_tokens"]*PRICE["output"]+w5*PRICE["write5"]+w1*PRICE["write1h"]+(u.get("cache_read_input_tokens") or 0)*PRICE["read"])/1e6
def fetch(name,budget=540,every=20):
    """the answers of a batch; waits up to budget seconds"""
    B=_load("batches.json"); K=[k for k in B if k==name or k.startswith(name+" #")]; assert K,name+" was never sent"; T0=time.time(); out={}
    for k in K:
        f=f"{FOLDER}/answers/{k}.jsonl" if FOLDER else "answers "+k.replace("/","-")+".jsonl"
        while not os.path.exists(f):
            if FOLDER:
                if time.time()-T0>budget: print(k,"no answers yet"); return None
                time.sleep(min(every,5)); continue
            s=json.loads(call("GET","messages/batches/"+B[k]["id"]))
            if s["processing_status"]=="ended":
                open(f+".part","wb").write(call("GET",s["results_url"])); os.rename(f+".part",f); break
            if time.time()-T0>budget: print(k,s["processing_status"],s["request_counts"]); return None
            time.sleep(every)
        C=_load("cost.json"); tot=0; use=dict(input=0,output=0,read=0,write=0); bad=[]
        for l in open(f,encoding="utf-8"):
            x=json.loads(l); r=x["result"]
            if r["type"]!="succeeded": bad.append((x["custom_id"],r["type"],str(r.get("error"))[:200])); out[x["custom_id"]]=None; continue
            m=r["message"]; out[x["custom_id"]]=m; u=m["usage"]; tot+=cost(u); use["input"]+=u["input_tokens"]; use["output"]+=u["output_tokens"]; use["read"]+=u.get("cache_read_input_tokens") or 0; use["write"]+=u.get("cache_creation_input_tokens") or 0
            assert m["model"].startswith(MODEL),m["model"]
        if k not in C: C[k]=dict(dollars=round(tot,4),n=B[k]["n"],**use); _save("cost.json",C); B[k]["done"]=True; _save("batches.json",B)
        print(f"{k}: {B[k]['n']} answers, ${tot:.2f} (${tot/max(1,B[k]['n']):.3f} each), {use}",("NOT DONE: "+str(bad[:5])) if bad else "")
    return out
def text(m): return "".join(c["text"] for c in m["content"] if c["type"]=="text") if m else ""
def picture(path,cache=False):
    import base64
    return {"type":"image","source":{"type":"base64","media_type":"image/jpeg","data":base64.b64encode(open(path,"rb").read()).decode()}}
