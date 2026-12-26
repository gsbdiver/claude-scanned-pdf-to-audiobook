"""short_phrases.py [N]: the shortest phrases of the script (under N sounds, 14 if not given) and what is heard of each: the voice is at its weakest there"""
import json,hashlib,os,sys
import numpy as np, sherpa_onnx
D=os.environ.get("PARAKEET_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=1,model_type="nemo_transducer")
def rs(a): n=int(len(a)*16000/24000); return np.interp(np.arange(n)*1.5,np.arange(len(a)),a).astype(np.float32)
N=int(sys.argv[1]) if len(sys.argv)>1 else 14; seen=set()
for n,ev in json.load(open(os.environ.get("SCRIPT","book.json"),encoding="utf-8")):
    for k,v,x in ev:
        if k!="p" or len(v)>=N or v in seen: continue
        seen.add(v); f="wav/cache/"+hashlib.sha1(("am_michael|"+v).encode()).hexdigest()+".npy"
        if not os.path.exists(f): print(n,repr(x),v,"not recorded yet"); continue
        a=np.load(f).astype(np.float32)/32768; s=R.create_stream(); s.accept_waveform(16000,np.concatenate([np.zeros(6400,np.float32),rs(a),np.zeros(9600,np.float32)])); R.decode_stream(s)
        print(n,repr(x),v,f"{len(a)/24000:.2f}s heard:",s.result.text)
