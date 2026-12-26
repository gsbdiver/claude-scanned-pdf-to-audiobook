"""strips.py OUT VOL:p.n[,p.n...] ... : the lines of the page round each marked place (api/doubts.json), one under the other on sheets, to look at them"""
import csv,json,os,re,sys,difflib
from PIL import Image,ImageDraw,ImageFont
V=os.environ.get("PROOF_VOLS",".").rstrip("/")+"/"; W=lambda s:re.findall(r"[^\W_]+",s.lower()); F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",19)
def strip(v,p,z,pad=1):
    R=[r for r in csv.DictReader(open(f"{V}{v}/ws/tsv/p-{p:03d}.tsv",encoding="utf-8",errors="ignore"),delimiter="\t",quoting=csv.QUOTE_NONE) if (r.get("text") or "").strip()]
    T=[]
    for r in R:
        for w in W(r["text"]): T.append((w,int(r["left"]),int(r["top"]),int(r["left"])+int(r["width"]),int(r["top"])+int(r["height"])))
    a=W(z["left"])[-9:]; b=W(z["text"]); c=W(z["right"])[:7]; q=a+b+c; t=[x[0] for x in T]; best=(0,0)
    for i in range(0,max(1,len(t)-len(q)//2)):
        s=sum(len(x) for x in set(t[i:i+len(q)+3])&set(q))
        if s>best[0]: best=(s,i)
    i=best[1]; m=difflib.SequenceMatcher(None,t[i:i+len(q)+6],q,autojunk=False); H=[i+x.a+k for x in m.get_matching_blocks() for k in range(x.size) if len(a)<=x.b+k<len(a)+len(b)] or [i+len(a)]
    y0=min(T[h][2] for h in H if h<len(T)); y1=max(T[h][4] for h in H if h<len(T)); im=Image.open(f"{V}{v}/ws/png/p-{p:03d}.png").convert("L"); w,h=im.size; lh=int(h*.0195)
    c=im.crop((int(w*.05),max(0,y0-lh*pad-12),int(w*.97),min(h,y1+lh*pad+12))); return c.resize((1480,int(c.height*1480/c.width)),Image.LANCZOS),y1-y0
def sheets(out,places,per=1500):
    S=[];n=0
    for v,p,k,pad in places:
        D=json.load(open(f"{V}{v}/api/doubts.json")); z=[x for x in D[str(p)]["places"] if x["n"]==k][0]; im,hh=strip(v,p,z,pad); S.append((f"{v} p{p}.{k}  {z['text'][:110]}",im))
    y=0;cur=[];pages=[]
    for t,im in S:
        if y+im.height+30>per and cur: pages.append(cur); cur=[]; y=0
        cur.append((t,im)); y+=im.height+30
    if cur: pages.append(cur)
    for i,c in enumerate(pages,1):
        H=sum(im.height+30 for _,im in c); sh=Image.new("L",(1480,H),255); d=ImageDraw.Draw(sh); y=0
        for t,im in c: d.rectangle((0,y,1480,y+28),fill=215); d.text((6,y+3),t,fill=0,font=F); sh.paste(im,(0,y+29)); y+=im.height+30
        sh.save(f"{out}{i}.png"); print(f"{out}{i}.png",sh.size,[t.split("  ")[0] for t,_ in c])
if __name__=="__main__":
    P=[]
    for a in sys.argv[2:]:
        v,_,l=a.partition(":")
        for x in l.split(","):
            pad=1
            if x.endswith("+"): x=x[:-1]; pad=3
            p,_,n=x.partition("."); P.append((v,int(p),int(n or 1),pad))
    sheets(sys.argv[1],P)
