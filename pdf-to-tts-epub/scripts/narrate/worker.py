"""worker.py SCRIPT.json OUTDIR ID [voice] -- one recorder of several: start one for each processor core ("1", "2back": an ID that ends in "back" begins at the end of the book). One thread each: two of
them are a third faster than one render.py with two threads. Every phrase has a lock file while it is being spoken and goes into the cache that render.py uses. The worker looks at SCRIPT.json before every phrase
and starts again from the top when the script has been remade, and waits for new work until a file named OUTDIR/stop exists: recording can begin while the spoken text is still being read.
Beside two workers there is memory for one listener (roll.py) on a machine with 8 GB, not for two."""
import hashlib,json,os,sys,time
import numpy as np, onnxruntime as ort
from kokoro_onnx import Kokoro
S,OUT,ID=sys.argv[1:4]; V=sys.argv[4] if len(sys.argv)>4 else "am_michael"; H=os.environ["KOKORO_DIR"]; C=os.path.join(OUT,"cache"); os.makedirs(C,exist_ok=True)
o=ort.SessionOptions(); o.intra_op_num_threads=1; o.inter_op_num_threads=1; o.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
K=Kokoro.from_session(ort.InferenceSession(H+"/kokoro-v1.0.onnx",o,providers=["CPUExecutionProvider"]),H+"/voices-v1.0.bin")
path=lambda v: os.path.join(C,hashlib.sha1((V+"|"+v).encode()).hexdigest()+".npy")
T=time.time(); n=a=0
def load():
    while True:
        try: m=os.path.getmtime(S); return m,[(name,v) for name,ev in json.load(open(S,encoding="utf-8")) for k,v,x in ev if k=="p"]
        except (OSError,ValueError): time.sleep(1)
while not os.path.exists(OUT+"/stop"):
    m,L=load(); new=False
    if ID.endswith("back"): L=L[::-1]                                    # this one comes from the end of the book
    for name,v in L:
        if os.path.exists(path(v)): continue
        if os.path.exists(OUT+"/stop"): break
        if os.path.getmtime(S)!=m: new=True; break
        k=path(v)[:-4]+".lock"
        try: os.close(os.open(k,os.O_CREAT|os.O_EXCL|os.O_WRONLY))
        except FileExistsError:
            if time.time()-os.path.getmtime(k)<900: continue             # another worker has it; a lock older than a quarter of an hour is left over
        s,_=K.create(v,voice=V,is_phonemes=True,trim=True); top=float(np.abs(s).max()) if len(s) else 0; s=s*(.98/top) if top>.98 else s
        t=path(v)[:-4]+f".{ID}.part.npy"; np.save(t,(np.clip(s,-1,1)*32767).astype("<i2")); os.replace(t,path(v)); os.remove(k); n+=1; a+=len(s)/24000
        if n%20==0: print(time.strftime("%H:%M"),ID,name,n,"phrases",round(a/60,1),"min of sound in",round((time.time()-T)/60,1),"min",flush=True)
    else:
        if not new: time.sleep(10)
print(ID,"stopped",n,round(a/60,1),flush=True)
