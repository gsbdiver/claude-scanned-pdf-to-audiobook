#!/usr/bin/env python3
"""firstused.py SECTION.md ... (in the project folder) -> does every line of say_project.py do its work?
Pairs of FIRST that are never used when the script is really made (a pair can stand in the text and still never fire: the sentence was already cut, or its closing quotation mark taken off),
pairs that change more than one place, and words of SOUNDS and BREATHS that this book does not have."""
import sys,os,re,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.getcwd())
import say
used=[0]*len(say.FIRST); old=say.pre
def pre(t):
    u=t
    for i,(a,b) in enumerate(say.FIRST):
        if a in u: used[i]+=u.count(a); u=u.replace(a,b)
    return old(t)
say.pre=pre; SECT=sys.argv[1:]
import runpy
sys.argv=["make_script.py",os.path.join(tempfile.gettempdir(),"firstused.json")]+sys.argv[1:]
import builtins; p=builtins.print; builtins.print=lambda *a,**k:None
try: runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"make_script.py"),run_name="__main__")
finally: builtins.print=p
for n,(a,b) in zip(used,say.FIRST):
    if not n: print("never used:",repr(a)[:140],"->",repr(b)[:80])
for n,(a,b) in zip(used,say.FIRST):
    if n>1: print("used",n,"times:",repr(a)[:140],"->",repr(b)[:80])
print(sum(1 for x in used if x),"of",len(used),"used")
try: import say_project as sp
except ImportError: sp=None
t="\n".join(open(f,encoding="utf-8").read() for f in SECT).replace("’","'")
print("sounds without a word here:",[k for k in getattr(sp,"SOUNDS",{}) if k not in t])
print("breaths that fit nothing:",[k for k in getattr(sp,"BREATHS",[]) if k.split("|")[0].strip().split()[-1] not in t])
