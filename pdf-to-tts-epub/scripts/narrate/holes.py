"""holes.py [SECONDS] -> where inside a phrase the voice is silent for that long (0.75), with the words heard on both sides"""
import json,hashlib,os,sys
import numpy as np, sherpa_onnx
D=os.environ["PARAKEET_DIR"]; L=float(sys.argv[1]) if len(sys.argv)>1 else .75
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=2,model_type="nemo_transducer")
def hear(a):
    n=int(len(a)*2/3); s=R.create_stream(); s.accept_waveform(16000,np.concatenate([np.zeros(4800,np.float32),np.interp(np.arange(n)*1.5,np.arange(len(a)),a).astype(np.float32),np.zeros(4800,np.float32)])); R.decode_stream(s); return s.result.text
for n,ev in json.load(open("book.json",encoding="utf-8")):
    for k,v,x in ev:
        if k!="p": continue
        a=np.load("wav/cache/"+hashlib.sha1(("am_michael|"+v).encode()).hexdigest()+".npy").astype(np.float32)/32768; w=a[:len(a)//240*240].reshape(-1,240); q=np.sqrt((w**2).mean(1)+1e-12)<0.003; run=0
        for i in range(10,len(q)-10):
            run=run+1 if q[i] else 0
            if run and not q[i+1] and run>=L*100: print(n,f"{run/100:.2f}s |",hear(a[max(0,(i-run)*240-60000):(i-run)*240])[-60:],"||",hear(a[i*240:i*240+60000])[:60])
