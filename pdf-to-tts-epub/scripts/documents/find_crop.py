#!/usr/bin/env python3
"""find_crop.py WORKSPACE OUT.jpg PAGE:"words near it"[:lines] ...  -> enlarged strips of the page around the words (found loosely in Tesseract's reading)"""
import csv, sys, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from rapidfuzz import fuzz
W=Path(sys.argv[1]); out=sys.argv[2]; S=[]
for a in sys.argv[3:]:
    p,q=a.split(":",1); m=re.match(r"(.*):(\d+)$",q); n=int(m[2]) if m else 1; q=m[1] if m else q; p=int(p)
    im=Image.open(W/"png"/f"p-{p:03d}.png").convert("L"); L={}
    for r in csv.DictReader(open(W/"tsv"/f"p-{p:03d}.tsv",encoding="utf-8"),delimiter="\t",quoting=csv.QUOTE_NONE):
        if (r["text"] or "").strip(): L.setdefault((int(r["block_num"]),int(r["par_num"]),int(r["line_num"])),[]).append(r)
    best=max(L.values(),key=lambda v:fuzz.partial_ratio(q.lower()," ".join(x["text"] for x in v).lower()))
    x0=min(int(r["left"]) for r in best); y0=min(int(r["top"]) for r in best); x1=max(int(r["left"])+int(r["width"]) for r in best); y1=max(int(r["top"])+int(r["height"]) for r in best); h=50*n
    allx=[int(r["left"]) for v in L.values() for r in v if len(v)>3]; x0=min(x0,min(allx or [x0])); x1=max(x1,max(int(v[-1]["left"])+int(v[-1]["width"]) for v in L.values() if len(v)>3) if any(len(v)>3 for v in L.values()) else x1)
    c=im.crop((max(0,x0-60),max(0,y0-h),min(im.width,x1+120),min(im.height,y1+h))); c=ImageOps.autocontrast(c,cutoff=(1,1)); s=1700/c.width; c=c.resize((1700,int(c.height*s)),Image.LANCZOS)
    t=Image.new("L",(1700,c.height+34),255); t.paste(c,(0,34)); ImageDraw.Draw(t).text((6,8),f"p{p}: {q}",fill=0); S.append(t)
H=sum(x.height for x in S); o=Image.new("L",(1700,H),255); y=0
for x in S: o.paste(x,(0,y)); y+=x.height
o.save(out,quality=90); print(out,o.size)
