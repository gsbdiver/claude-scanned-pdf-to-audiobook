"""hear.py BOOK.json WAVDIR N REGEX [REGEX ...] -> the first N recorded phrases that match, written back down by the listener, phrase by phrase"""
import hashlib,json,os,re,sys
import numpy as np, sherpa_onnx
D=os.environ["PARAKEET_DIR"]
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=2,model_type="nemo_transducer")
S=json.load(open(sys.argv[1],encoding="utf-8")); C=sys.argv[2]+"/cache/"; N=int(sys.argv[3])
def res(x): n=int(len(x)*2/3); return np.interp(np.arange(n)*1.5,np.arange(len(x)),x).astype("float32")
def hear(v):
    p=C+hashlib.sha1(("am_michael|"+v).encode()).hexdigest()+".npy"
    if not os.path.exists(p): return None
    a=np.load(p).astype("float32")/32768; s=R.create_stream(); z=np.zeros(4000,dtype="float32"); s.accept_waveform(16000,np.concatenate([z,res(a),z])); R.decode_stream(s); return s.result.text
if __name__=="__main__":
    for q in sys.argv[4:]:
        n=0
        for name,ev in S:
            P=[e for e in ev if e[0]=="p"]
            for i,e in enumerate(P):
                if n>=N or not re.search(q,e[2]): continue
                t=hear(e[1]); 
                if t is None: continue
                j=i+1
                while j<len(P) and P[j][2]=="": t+=" / "+(hear(P[j][1]) or "?"); j+=1
                n+=1; m=re.search(q,e[2]); print(f"{name} [{q}] text: {e[2][max(0,m.start()-40):m.end()+50]}\n      heard: {t[:260]}")
