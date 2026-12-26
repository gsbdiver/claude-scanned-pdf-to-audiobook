"""hearnew.py OLD.json NEW.json WAVDIR [THREADS] -> every phrase of NEW whose sound is not in OLD: the text and what the listener hears of the recording, played alone; "=" when both are the same after normalizing"""
import json,sys,hashlib,os,re
sys.path[:0]=["."]
import numpy as np, sherpa_onnx
from plain_words import nrm
D=os.environ.get("PARAKEET_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"); T=int(sys.argv[4]) if len(sys.argv)>4 else 2
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=T,model_type="nemo_transducer")
old={e[1] for k,ev in json.load(open(sys.argv[1],encoding="utf-8")) for e in ev if e[0]=="p"}; same=n=0
def res(x): m=int(len(x)*2/3); return np.interp(np.arange(m)*1.5,np.arange(len(x)),x).astype("float32")
for k,ev in json.load(open(sys.argv[2],encoding="utf-8")):
    i=0
    while i<len(ev):
        if ev[i][0]!="p": i+=1; continue
        grp=[ev[i][1]]; tx=ev[i][2]; j=i
        while j+2<len(ev) and ev[j+2][0]=="p" and ev[j+2][2]=="": j+=2; grp.append(ev[j][1])
        i=j+1
        if all(v in old for v in grp): continue
        n+=1; a=[]
        for v in grp:
            p=sys.argv[3]+"/cache/"+hashlib.sha1(("am_michael|"+v).encode()).hexdigest()+".npy"
            if not os.path.exists(p): a=None; break
            a+=[np.load(p).astype("float32")/32768,np.zeros(2880,"float32")]
        if a is None: print(k,"NOT RECORDED",tx[:80]); continue
        x=res(np.concatenate(a)); s=R.create_stream(); z=np.zeros(4000,"float32"); s.accept_waveform(16000,np.concatenate([z,x,z])); R.decode_stream(s); h=s.result.text
        if nrm(tx)==nrm(h): same+=1; continue
        r,g=nrm(tx).split(),nrm(h).split()
        import difflib
        d=[(" ".join(r[a0:a1])," ".join(g[b0:b1])) for op,a0,a1,b0,b1 in difflib.SequenceMatcher(None,r,g,autojunk=False).get_opcodes() if op!="equal"]
        print(f"{k} | {tx[:110]}\n      {d[:12]}")
print(n,"new sentences,",same,"heard word for word")
