#!/usr/bin/env python3
"""saytest.py [FILE] [--write]   checks the rules of narration against examples whose answer is known (saytest.txt beside this script).

Every example was once said wrongly in a real book, or guards a rule that a later one could break. Run it after every change to say.py,
cablese.py, sentences.py, grammar.py, make_script.py or a list of sounds, and with every new version of misaki or spaCy:
    python saytest.py            prints what differs and ends with an error if anything does
A volume's own say_project.py must not lie in the directory where you run it: the examples are for the general rules.

The file:   a line of print
            = what is said (the text that make_script.py records, in words)
            ~ sounds that must be in it, in this order, separated by " | "        (optional)
A line that begins with "§" is a telegram (CABLE = True). A line that begins with "@" says for what kind of book the examples below it are: "@ Vietnam" (names and
acronyms of the Pentagon Papers have the right of way; so it begins) or "@ other books" (say.about() decides this for a real book). After "=== script" comes a small chapter in Markdown, and after "=== phrases" the phrases and
pauses that make_script.py must make of it. --write puts the present answers into the file: only after you have read every one that changed."""
import json, os, re, subprocess, sys, tempfile
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import say as S; S.VIETNAM=True
import sentences as T
from say import say,plain
F=[a for a in sys.argv[1:] if a!="--write"]; F=F[0] if F else os.path.join(D,"saytest.txt"); W="--write" in sys.argv
text=open(F,encoding="utf-8").read(); lines,_,rest=text.partition("=== script\n"); md,_,want=rest.partition("=== phrases\n")
bad=n=0; out=[]; L=lines.split("\n"); i=0
while i<len(L):
    l=L[i]; i+=1
    if not l.strip() or l.startswith("# "): out.append(l); continue
    if l.startswith("@ "): S.VIETNAM="Vietnam" in l; S.STERLING=not S.VIETNAM; out.append(l); continue
    exp=snd=None
    while i<len(L) and L[i][:2] in ("= ","~ "):
        if L[i][0]=="=": exp=L[i][2:]
        else: snd=L[i][2:]
        i+=1
    S.CABLE=l.startswith("§"); s=say(l.lstrip("§")); got=plain(s); n+=1; out+=[l,"= "+got]
    if snd is not None:
        out.append("~ "+snd); p=" ".join(T.pieces(s)); k=0
        for x in snd.split(" | "):
            j=p.find(x,k)
            if j<0: bad+=1; print("SOUND  ",l,"\n   wanted",x,"\n   in    ",p); break
            k=j+len(x)
    if got!=exp: bad+=1; print("WORDS  ",l,"\n   wanted",exp,"\n   got   ",got)
S.CABLE=False; S.VIETNAM=True; S.STERLING=False
if md.strip():
    with tempfile.TemporaryDirectory() as d:
        open(d+"/test.md","w",encoding="utf-8").write(md)
        r=subprocess.run([sys.executable,D+"/make_script.py","t.json","test.md"],cwd=d,capture_output=True,text=True)
        if r.returncode: print(r.stderr[-2000:]); sys.exit("make_script.py stopped with an error")
        ev=json.load(open(d+"/t.json",encoding="utf-8"))[0][1]
    P=[]
    for e in ev:
        if e[0]=="p": P.append([e[1],e[2],0])
        elif P: P[-1][2]=max(P[-1][2],e[1])
    got=[f"{t} | {p} | {g}" for p,t,g in P]; n+=len(got)
    if got!=want.strip().split("\n"):
        import difflib
        for x in difflib.unified_diff(want.strip().split("\n"),got,"wanted","got",lineterm="",n=0): print("SCRIPT ",x)
        bad+=1
    want="\n".join(got)+"\n"
for w,s in dict.fromkeys(T.UNPLACED): bad+=1; print("NO PLACE for the sound of",repr(w),"in:",s)
if W: open(F,"w",encoding="utf-8").write("\n".join(out)+"=== script\n"+md+"=== phrases\n"+want); print("written:",F)
print(n,"examples,",bad,"differ"); sys.exit(1 if bad and not W else 0)
