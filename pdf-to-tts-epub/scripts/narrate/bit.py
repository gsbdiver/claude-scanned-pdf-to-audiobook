"""bit.py "words" START END [..]: plays only seconds START to END of the recorded phrase that contains these words to the listener. With 0 99 it plays the whole phrase.
The way to settle a finding of listen_back.py: in a long stretch the listener swallows a word or takes a name for another; alone it is right two times in three."""
import json,hashlib,os,sys
import numpy as np, sherpa_onnx
D=os.environ.get("PARAKEET_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=2,model_type="nemo_transducer")
def rs(a): n=int(len(a)*16000/24000); return np.interp(np.arange(n)*1.5,np.arange(len(a)),a).astype(np.float32)
B=json.load(open("book.json",encoding="utf-8")); A=sys.argv[1:]
for i in range(0,len(A),3):
    q,s0,s1=A[i],float(A[i+1]),float(A[i+2])
    for n,ev in B:
        for k,v,x in ev:
            if k=="p" and x and q in x:
                a=np.load("wav/cache/"+hashlib.sha1(("am_michael|"+v).encode()).hexdigest()+".npy").astype(np.float32)/32768
                b=a[int(s0*24000):int(s1*24000)]; s=R.create_stream(); s.accept_waveform(16000,np.concatenate([np.zeros(8000,np.float32),rs(b),np.zeros(9600,np.float32)])); R.decode_stream(s)
                print(f"{n} [{q}] {s0}-{s1}s of {len(a)/24000:.1f}s heard: {s.result.text}")
