#!/usr/bin/env python3
"""stars.py WORKSPACE PAGES -- counts the rows of asterisks on the page pictures and compares with the rows in clean/ ("* * *")"""
import sys,re
import numpy as np
from PIL import Image
ws=sys.argv[1]
def rng(s):
    for part in s.split(","):
        x,_,y=part.partition("-"); yield from range(int(x),int(y or x)+1)
for p in rng(sys.argv[2]):
    im=np.array(Image.open(f"{ws}/png/p-{p:03d}.png").convert("L")); H,W=im.shape
    a=im[330:H-420,330:W-330]; bg=np.median(a); ink=(a<bg-60)
    # drop specks: rows profile
    prof=ink.sum(1); on=prof>=3
    # rows of text = runs of 'on'
    runs=[];s=None
    for i,v in enumerate(on):
        if v and s is None: s=i
        if not v and s is not None:
            runs.append((s,i)); s=None
    if s is not None: runs.append((s,len(on)))
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1]<=3: m[-1]=(m[-1][0],r[1])
        else: m.append(r)
    stars=[]
    for y0,y1 in m:
        h=y1-y0
        if not 8<=h<=34: continue
        cols=np.where(ink[y0:y1].sum(0)>0)[0]
        if len(cols)==0: continue
        # groups of columns
        g=[[cols[0],cols[0]]]
        for c in cols[1:]:
            if c-g[-1][1]<=6: g[-1][1]=c
            else: g.append([c,c])
        g=[x for x in g if x[1]-x[0]>=8]
        if not 2<=len(g)<=7: continue
        w=[x[1]-x[0] for x in g]
        if max(w)>34: continue
        gaps=[g[i+1][0]-g[i][1] for i in range(len(g)-1)]
        if min(gaps)<18: continue
        x0=g[0][0]+330; x1=g[-1][1]+330
        stars.append((y0+330,x0,x1,len(g)))
    t=open(f"{ws}/clean/p-{p:03d}.txt",encoding="utf-8").read()
    n=len(re.findall(r"(?m)^\*(?: ?\*)+\s*$",t))
    flag="" if n==len(stars) else "   <<<<"
    print(p,"picture",len(stars),"text",n,flag,stars if flag else "")
