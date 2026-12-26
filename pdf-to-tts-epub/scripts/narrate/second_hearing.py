"""second_hearing.py pNN.txt SECTION... : second opinion on the findings of listen_back.py. Every stretch with a TWICE, NUMBER, LOST, ADDED or OTHER line is
transcribed again, sentence by sentence from the recording itself; what only one of the two hearings has is the listener's slip, what both have is printed as STAYS."""
import json,hashlib,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sherpa_onnx, jiwer
from difflib import SequenceMatcher
from plain_words import nrm
D=os.environ.get("PARAKEET_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=1,model_type="nemo_transducer")
def rs(a): n=int(len(a)*16000/24000); return np.interp(np.arange(n)*1.5,np.arange(len(a)),a).astype(np.float32)
def hear(v):
    a=np.load("wav/cache/"+hashlib.sha1(("am_michael|"+v).encode()).hexdigest()+".npy").astype(np.float32)/32768
    s=R.create_stream(); s.accept_waveform(16000,np.concatenate([np.zeros(4800,np.float32),rs(a),np.zeros(8000,np.float32)])); R.decode_stream(s); return s.result.text
def kind(x,y,r,h,q):
    X,Y="".join(x),"".join(y); near=h[max(0,q.hyp_start_idx-1):q.hyp_end_idx+1]; text=r[max(0,q.ref_start_idx-2):q.ref_end_idx+2]
    if any(p==s and len(p)>1 and not any(m==n==p for m,n in zip(text,text[1:])) for p,s in zip(near,near[1:])): return "TWICE"
    if X==Y or X.replace("o","0")==Y.replace("o","0"): return ""
    if re.search(r"\d",X+Y): return "NUMBER"
    b=r[q.ref_start_idx-1] if q.ref_start_idx else ""
    if not y and b and any(SequenceMatcher(None,b+X,m).ratio()>=.6 for m in near if m not in text): return "spelling"
    if (not y and any(m!=X and m.endswith(X) for m in near)) or (len(X)==1 and len(Y)<=4): return "spelling"
    if SequenceMatcher(None,X,Y).ratio()>=.5: return "spelling"
    return "LOST" if not y else "ADDED" if not x else "OTHER"
L=open(sys.argv[1],encoding="utf-8").read().split("\n"); secs=sys.argv[2:]; per=[[]]
for l in L:
    if re.match(r"\S+\.json \d+ of",l): per.append([])
    elif re.match(r"\s+(TWICE|NUMBER|LOST|ADDED|OTHER)\s+\d+:\d\d",l): per[-1].append(l)
S=dict(json.load(open(os.environ.get("SCRIPT","book.json"),encoding="utf-8"))); off=0
for s,F in zip(secs,per):
    log=json.load(open(f"wav/{s}.json",encoding="utf-8")); 
    import wave; w=wave.open(f"wav/{s}.wav"); dur=w.getnframes()/w.getframerate(); st=[off+x[0] for x in log]+[off+dur]; done=set()
    for l in F:
        m=re.match(r"\s+(\w+)\s+(\d+):(\d\d) \[(.*?)\] text (.*)$",l); t=int(m[2])*60+int(m[3]); left,_,right=m[4].partition(" _ "); 
        word=re.match(r"'(.*?)', heard",m[5]); word=word[1] if word else ""
        # the sentence of that stretch which holds these words
        G=[i for i in range(len(log)) if t-1.5<=st[i]<t+29]; best=None
        for i in G:
            j=i+1
            while j<len(log) and log[j][1]=="": j+=1
            if log[i][1]=="" : continue
            r=nrm(log[i][1]); k=" ".join(x for x in (left,word,right) if x)
            if k and k in r: best=(i,j); break
        if best is None: print("LOOK ",s,l.strip(),"(sentence not found by itself)"); continue
        if best in done: 
            continue
        done.add(best); i,j=best; h=" ".join(hear(log[z][2]) for z in range(i,j)); ref,hyp=nrm(log[i][1]),nrm(h); o=jiwer.process_words(ref,hyp); r,hh=ref.split(),hyp.split(); left_=[]
        for q in o.alignments[0]:
            if q.type=="equal": continue
            x,y=r[q.ref_start_idx:q.ref_end_idx],hh[q.hyp_start_idx:q.hyp_end_idx]; k=kind(x,y,r,hh,q)
            if k and k!="spelling": left_.append(f"{k} text {' '.join(x)!r} heard {' '.join(y)!r}")
        print(("STAYS" if left_ else "fine "),s,l.strip(),"||","; ".join(left_),("|| "+h[:260]) if left_ else "")
    off+=dur
