#!/usr/bin/env python3
"""turn.py PDF WS PAGE ... : pages that lie on their side. Reads each one turned by 0, 90, 180 and 270 degrees, keeps the turn in which
Tesseract finds the most real words, and prepares the page again (prep_pages.py) from the turned picture."""
import os,re,subprocess,sys
from PIL import Image
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,HERE)
import lexicon
pdf,W,*P=sys.argv[1:]
for p in P:
    f=f"{W}/png/p-{int(p):03d}.png"; im=Image.open(f).convert("L"); B=(-1,0)
    for a in (0,90,270,180):
        t=f"{W}/png/turn.png"; im.rotate(a,expand=True).resize([x*2//3 for x in im.rotate(a,expand=True).size]).save(t)
        s=subprocess.run(["tesseract",t,"-","--psm","6","-l","eng"],capture_output=True,text=True).stdout; n=sum(len(w)>3 and lexicon.known(w.lower()) for w in re.findall(r"[A-Za-z]+",s)); B=max(B,(n,a),key=lambda x:x[0])
    os.remove(t); print("page",p,"turned by",B[1],"-",B[0],"words")
    if B[1]:
        im.rotate(B[1],expand=True).save(f); k=f"p-{int(p):03d}"
        for g in (f"tsv/{k}.tsv",f"draft/{k}.txt",f"fused/{k}.tsv",f"level/{k}.png",f"img/p{int(p):03d}a.jpg",f"img/p{int(p):03d}b.jpg"):
            if os.path.exists(f"{W}/{g}"): os.remove(f"{W}/{g}")
        subprocess.run([sys.executable,HERE+"/prep_pages.py",pdf,W,"--pages",str(int(p))],check=True)
