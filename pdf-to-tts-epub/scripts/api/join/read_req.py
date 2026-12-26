"""read_req.py : the V.B volumes read once through from the text alone, for sense"""
import sys,os,json,re
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: cfg.py, titles.py, books.py, decide.py
import api; from vdocs import *; from plan_req import docs,slipped,PART
READ="""You read the proofread pages of original documents of the Pentagon Papers (telegrams, memoranda, estimates, letters of 1954 to 1963, partly retyped by typists in 1968) once through, as the last pair of eyes before they are read aloud to a man who listens to every word. Two proofreaders have compared them with pictures of the pages, and most typing slips have been corrected already. What is left is rare, perhaps one place in a thousand words.

Lines that begin with @ are marks and headings (@head, @date, @num, @class, @sign, @left, @note a footnote, @table rows of a table); everything else is text. `<<` and `>>` mark a paragraph that runs over a page. Telegrams leave out articles, verbs and small words and are full of abbreviations: that is their style.

Report only the places where the text as it stands cannot be right, or would make a listener stop:
- a word that makes no sense where it stands (often a real word that looks like the right one), a missing or doubled word that breaks the sentence;
- a date, figure, unit or name that contradicts the text around it or the heading;
- a sentence that begins or ends in the middle at a page break (the next page does not go on where the last one stopped), pages in the wrong order, a paragraph cut in two or two glued together, a heading inside a paragraph or a paragraph that is really a heading, remains of page headings, stamps, message routing inside the text;
- the description of a table or map that cannot be understood when heard or does not agree with the rows above it.

Do not report style, telegraph English, clumsy or old-fashioned wording, loose grammar, abbreviations, punctuation, spelling variants of Vietnamese names, or what the authors believed.

Answer with one JSON line for each place and nothing else, or with {} when there is none:
{"page": 241, "text": "the exact words, at most 12", "why": "in a few words", "likely": "what was probably meant, written the same way"}"""
if __name__=="__main__":
    Q=[]
    for v in PART:
        S=slips(v); cur=[]; n=0; k=0; PG=[p for _,_,P in docs(v) for p in P]; LP=[p for p in LIST.get(v,[])]
        for p in LP+PG:
            t=f"=== page {p}\n{slipped(v,p,S).strip()}"; cur.append(t); n+=len(t.split())
            if n>2500: Q.append((f"{v}__{k}","\n\n".join(cur))); k+=1; cur=cur[-1:]; n=0
        if n: Q.append((f"{v}__{k}","\n\n".join(cur)))
    R=[{"custom_id":i,"params":{"model":api.MODEL,"max_tokens":12000,"output_config":{"effort":"high"},"system":[{"type":"text","text":READ,"cache_control":{"type":"ephemeral","ttl":"1h"}}],"messages":[{"role":"user","content":t}]}} for i,t in Q]
    print(len(R),"stretches",sum(len(t.split()) for _,t in Q),"words"); api.send("text readvb",R,.035)
