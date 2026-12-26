"""text_req.py VOL ... : the requests that need no picture: which footnotes are read, telegrams in capitals, a read-through for sense"""
import sys,os,json,re,io,contextlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: cfg.py, titles.py, books.py, decide.py
import api
from arch import *; from cfg import CFG
def req(i,sys_,txt,mx=16000,eff="high"): return {"custom_id":i,"params":{"model":api.MODEL,"max_tokens":mx,"output_config":{"effort":eff},"system":[{"type":"text","text":sys_,"cache_control":{"type":"ephemeral","ttl":"1h"}}],"messages":[{"role":"user","content":txt}]}}
NOTES="""You prepare the footnotes of a history (the Pentagon Papers, a Defense Department study of 1968) for an audiobook. The listener hears the text; a footnote is read straight after its paragraph, but only if it says something worth hearing: a fact, an explanation, a qualification, a quotation, a comment of the authors, a doubt about a source. A note that only names its source (document, message, date, file, page, classification, "Ibid.", "See ...") is dropped. When in doubt whether a bare reference is interesting: drop it.

You get for every note its number, the end of the sentence that carries its mark, and the note as printed. Answer with one JSON line for each note and nothing else:
{"n": "12", "read": false}
{"n": "13", "read": true, "text": "The note as it is to be read."}

"text" holds the note's own words, unchanged and in their order, with the parts cut out that only name a source: titles, file numbers, dates of documents, pages, classification marks such as (TS) or (SECRET), "Ibid.". What is left must be whole sentences that make sense when heard after the paragraph. Add nothing of your own; if a sentence needs a word or two to stand alone (who is speaking, what "it" is), put them in square brackets. Keep the source where the sentence needs it ("According to a memorandum of General Taylor, ..."). Do not write abbreviations out."""
CAPS="""These are telegrams that were typed entirely in capital letters. Write each one in ordinary letters, as a careful editor would: capitals only at the start of a sentence and for names, nationalities, months, titles before a name, code names of operations, and abbreviations (US, USG, GVN, DRV, SVN, RVN, ARVN, RVNAF, VC, MACV, COMUSMACV, CINCPAC, JCS, DOD, III MAF, II CORPS as II Corps, 173rd Airborne Brigade). Change nothing else: no word, no figure, no punctuation mark, no spelling, no order. `[[?...]]`, `>` at the beginning and numbers in braces like {12} stay as they are.

Answer with one JSON line for each paragraph and nothing else: {"id": 412, "text": "..."}"""
READ="""You read the proofread text of a volume of the Pentagon Papers (a Defense Department study typed in 1968) once through, as the last pair of eyes before it is read aloud to a man who listens to every word. Two proofreaders have compared it with pictures of the pages, and most typing slips of 1968 have been corrected already. What is left is rare, perhaps one place in a thousand words.

Report only the places where the text as it stands cannot be right, or would make a listener stop:
- a word that makes no sense where it stands (often a real word that looks like the right one), a missing or doubled word that breaks the sentence;
- a date, figure, unit or name that contradicts the text around it;
- a sentence that begins or ends in the middle, a paragraph cut in two or two glued together, a heading inside a paragraph or a paragraph that is really a heading, remains of page headings, stamps, message routing;
- the description of a table or map that cannot be understood when heard.

Do not report style, clumsy or old-fashioned wording, loose grammar, telegraph style in cables, abbreviations, punctuation, spelling variants of Vietnamese names, or what the authors believed.

Every paragraph has its number in front. Answer with one JSON line for each place and nothing else, or with {} when there is none:
{"id": 412, "text": "the exact words, at most 12", "why": "in a few words", "likely": "what was probably meant, written the same way"}"""
def main(V):
    N_=[];C_=[];R_=[]
    for v in V:
        with contextlib.redirect_stdout(io.StringIO()): P,L,N,log,bad,left=split(v,CFG[v])
        ctx={}
        for p,b,sec in L:
            for m in re.finditer(r"\{(\d+[a-z]?|[a-z*]+)\}",b): ctx.setdefault((sec,m[1]),re.sub(r"\{\w+\}","",b[max(0,m.start()-260):m.start()]))
        for sec in N:
            I=[(n,x) for n,x in N[sec].items() if (sec,n) in ctx]
            for k in range(0,len(I),45): N_.append(req(f"{v}__{re.sub(r'[^0-9A-Za-z]+','-',sec)}__{k}",NOTES,"\n\n".join(f"Note {n}. The text: ...{ctx[(sec,n)]}\nThe note: {' // '.join(x)}" for n,x in I[k:k+45])))
        caps=[(i,b) for i,(p,b,_) in enumerate(L) if not b.startswith(("#","[Table","[Figure")) and sum(c.isalpha() for c in b)>40 and sum(c.isupper() for c in b)>.8*sum(c.isalpha() for c in b)]
        for k in range(0,len(caps),25): C_.append(req(f"{v}__{k}",CAPS,"\n\n".join(f"[{i}] {b}" for i,b in caps[k:k+25])))
        cur=[];n=0;k=0
        for i,(p,b,_) in enumerate(L):
            b=re.sub(r"\s*\{(?:\d+[a-z]?|[a-z*]+)\}","",b); cur.append(f"[{i}] {b}"); n+=len(b.split())
            if n>2600: R_.append(req(f"{v}__{k}",READ,"\n\n".join(cur))); k+=1; cur=cur[-1:]; n=0
        if n: R_.append(req(f"{v}__{k}",READ,"\n\n".join(cur)))
        json.dump([[p,b,s] for p,b,s in L],open(f"L {v}.json","w",encoding="utf-8"),ensure_ascii=False); json.dump(N,open(f"N {v}.json","w",encoding="utf-8"),ensure_ascii=False)
        print(v,"notes",sum(len(x) for x in N.values()),"caps",len(caps),"stretches",k+1)
    return N_,C_,R_
if __name__=="__main__":
    N_,C_,R_=main(sys.argv[1:]); 
    api.send("text notes",N_,.06); C_ and api.send("text caps",C_,.05); api.send("text read",R_,.05)
