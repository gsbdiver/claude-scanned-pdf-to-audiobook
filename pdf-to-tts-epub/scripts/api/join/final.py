"""final.py [VOL ...] : body + title, introduction and the sentence over the chronology -> final/<name>.md"""
import sys,re,subprocess,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: cfg.py, titles.py, books.py, decide.py
from titles import T,CH; from cfg import CFG
os.makedirs("final",exist_ok=True)
for v in sys.argv[1:] or T:
    r=subprocess.run([sys.executable,os.path.join(HERE,"fin.py"),v],capture_output=True,text=True); 
    for l in (r.stdout+r.stderr).split("\n"):
        if re.search(r"post|left:|Error|telegram not placed",l): print("  ",l.strip()[:200])
    t,file,intro,ch=T[v]; s=open(f"{CFG[v]['name']}.body.md",encoding="utf-8").read(); s=re.sub(r"\A# [^\n]*\n+","",s)
    if ch:
        s,n=re.subn(r"(?m)^(## Chronology[^\n]*)\n",lambda m:m[1]+"\n\n"+CH.format(ch)+"\n",s,count=1); assert n==1,v
    for w in (r"\n\n\[Note: Source: [^\n]*\]",r"\n\nSource: [^\n]*$",r" \[sic\]"):
        s,n=re.subn(w,"",s,flags=re.M)
        if n: print("   taken out:",n,w[:50])
    s=f"# {t}\n\n*{intro}*\n\n"+s.strip()+"\n"; open(f"final/{file}.md","w",encoding="utf-8").write(s); print(v,len(s.split()),"words",len(re.findall(r"(?m)^## ",s)),"chapters")
