"""marks.py VOL ... : do the footnote marks in the text and the numbers of the footnote lists fit? A chapter whose marks start again at 1 without a list of its own means a list
that has no heading on the page: its notes then stand in the text, and other notes are read at its marks. Put "## FOOTNOTES" before it (cfg.py, "pre")."""
import io,contextlib,os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]
from arch import *; from cfg import CFG
for v in sys.argv[1:] or CFG:
    with contextlib.redirect_stdout(io.StringIO()): P,L,N,log,bad,left=split(v,CFG[v])
    S={}
    for p,b,s in L:
        for m in re.finditer(r"\{(\d+)\w?\}",b): S.setdefault(s,[]).append((int(m[1]),p))
    print("==",v,{k:len(N[k]) for k in N})
    for s,q in S.items():
        n=[a for a,_ in q]; again=[p for (a,_),(b,p) in zip(q,q[1:]) if b<a-5]
        print(f"   text of {s}: {len(n)} marks up to {max(n)}, list has {len(N.get(s,{}))}; missing",[x for x in range(1,max(n)+1) if x not in n][:12],"twice",sorted({x for x in n if n.count(x)>1})[:12],"<-- marks start again on page "+str(again) if again else "")
    for p,b,s in L:
        if re.match(r"\d{1,3}\. (?:Ibid|See |JCSM|Memo|Msg|CINCPAC|COMUSMACV|The New York Times)",b): print("   looks like a footnote in the text, page",p,b[:80])
