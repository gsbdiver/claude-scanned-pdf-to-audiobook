"""lengths.py: recorded phrases whose length does not fit their text (a sentence broken off, a sound dragged out), and phrases with a long hole inside"""
import json,hashlib,os,sys
import numpy as np
S=json.load(open(os.environ.get("SCRIPT","book.json"),encoding="utf-8")); R=[]
for n,ev in S:
    for k,v,x in ev:
        if k!="p": continue
        f="wav/cache/"+hashlib.sha1(("am_michael|"+v).encode()).hexdigest()+".npy"
        if not os.path.exists(f): continue
        a=np.load(f).astype(np.float32)/32768; d=len(a)/24000; L=sum(c.isalpha() or c in "ˈˌ" for c in v)
        w=a[:len(a)//240*240].reshape(-1,240); e=np.sqrt((w**2).mean(1)+1e-12); q=e<0.003; best=run=0
        for z in q[10:-10]: run=run+1 if z else 0; best=max(best,run)
        R.append((d/max(L,1),d,L,best/100,float(np.abs(a).max()),float(np.sqrt((a**2).mean())),n,x,v))
r=np.array([x[0] for x in R if x[2]>25]); m,s=r.mean(),r.std(); print(len(R),"phrases, seconds a sound:",round(m,4),"+-",round(s,4))
for x in sorted(R):
    if x[2]>25 and abs(x[0]-m)>4*s: print("LENGTH",x[6],f"{x[1]:.1f}s for {x[2]} sounds ({(x[0]-m)/s:+.1f})",(x[7] or x[8])[:140])
for x in R:
    if x[3]>=0.75: print("HOLE",x[6],f"{x[3]:.2f}s",(x[7] or x[8])[:160])
    if x[4]>=0.999: print("CLIPPED",x[6],(x[7] or x[8])[:100])
g=np.array([x[5] for x in R]); print("loudness of phrases: median",round(float(np.median(g)),4)); 
for x in R:
    if x[5]<np.median(g)*.45 or x[5]>np.median(g)*2: print("LOUDNESS",x[6],round(x[5],4),(x[7] or x[8])[:120])
