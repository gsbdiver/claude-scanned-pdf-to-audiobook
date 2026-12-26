"""roll.py PLAN.json -- run beside the workers: as soon as every sentence of a part is spoken, put its sections together (render.py), pack the part (pack.py) and listen to it (listen_back.py).
So the listening keeps pace with the recording, and a fault that would come back in every part is found after the first hour, not at the end. One part at a time, one listener only.
Works in the project folder: book.json, wav/ (cache and sections), parts/, lb/ (what was heard, the findings of listen_back.py and of smallwords.py). A part whose lb/NAME.ok exists is passed over: remove it to hear the part again."""
import hashlib,json,os,subprocess,sys,time
P=json.load(open(sys.argv[1],encoding="utf-8")); V="am_michael"; os.makedirs("lb",exist_ok=True); os.makedirs("parts",exist_ok=True)
path=lambda v: "wav/cache/"+hashlib.sha1((V+"|"+v).encode()).hexdigest()+".npy"
def ready(S):
    try: B=dict(json.load(open("book.json",encoding="utf-8")))
    except (OSError,ValueError): return False
    return all(os.path.exists(path(v)) for s in S for k,v,x in B[s] if k=="p")
H=os.path.dirname(os.path.abspath(__file__)); E={**os.environ,"LB_THREADS":"1"}
def run(c,*r,out): return subprocess.run(["nice","-n","3",sys.executable,os.path.join(H,c),*r],env=E,stdout=open(out,"w"),stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
for name,title,secs in P["parts"]:
    S=[s for s,_ in secs]
    if os.path.exists(f"lb/{name}.ok"): continue
    while not ready(S): time.sleep(15)
    Q=dict(P); Q["parts"]=[[name,title,secs]]; json.dump(Q,open("plan_one.json","w"),ensure_ascii=False)
    a=run("render.py","book.json","wav","--only",",".join(S),"--threads","1",out=f"lb/{name}.render.log"); b=run("pack.py","plan_one.json","wav","parts",out=f"lb/{name}.pack.log")
    c=run("listen_back.py",f"parts/{name}.m4a",*[f"wav/{s}.json" for s in S],"--heard",f"lb/{name}.json",out=f"lb/{name}.txt")
    run("smallwords.py",sys.argv[1],"lb","wav",name,out=f"lb/{name} small words.txt")
    print(time.strftime("%H:%M"),name,"render",a,"pack",b,"listen",c,flush=True)
    if not (a or b or c): open(f"lb/{name}.ok","w").close()
print("all parts done",flush=True)
