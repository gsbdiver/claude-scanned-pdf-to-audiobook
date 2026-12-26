"""plan_req.py : one text request for each numbered document of V.B.3 III, IV and V.B.4: heading, opening line, footnotes, lines in the middle of the text"""
import sys,os,json,re
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[".",HERE,os.path.join(HERE,".."),os.path.join(HERE,"..","..","kit","join")]        # the working folder first: cfg.py, titles.py, books.py, decide.py
import api; from vdocs import *
from books import OFF,START,LISTED,PART                        # see "books example.py"
def docs(v):
    """[(number, entry, [pages])]"""
    w,a,b=LISTED.get(v,(v,0,10**6)); R,_=entries(w); R={k:x for k,x in R.items() if a<=k<=b}       # the list may stand in another volume
    PG=pages(v); st={}
    for k in sorted(R):
        s=R[k][1]; st[k]=START.get((v,k)) or next(s-o for a,o in reversed(OFF[v]) if s-o>=a)
        assert "@new" in page(v,st[k]),(v,k,st[k])
    ks=sorted(R); out=[]
    for i,k in enumerate(ks):
        end=st[ks[i+1]]-1 if i+1<len(ks) else PG[-1]; out.append((k,re.sub(r"\s*\| page \d+$","",R[k][0]),[p for p in PG if st[k]<=p<=end]))
    return out
def slipped(v,n,S):
    t=page(v,n)
    for x in S.get(n,[]):
        a,b,c=x["printed"],x["meant"],x["context"]; i=t.find(c); j=t.find(a,i) if i>=0 else -1
        if 0<=j<=i+len(c): t=t[:j]+b+t[j+len(a):]
    return t
def ask(v,P,S):
    """what needs a decision: @new after the first, notes, heading lines after the text has begun"""
    news=[];notes=[];ins=[];op=False;first=True
    for n in P:
        k=0
        for l in slipped(v,n,S).split("\n"):
            l=l.strip()
            if not l: continue
            m=re.match(r"@(\w+)\s*(.*)",l)
            if m and m[1]=="new": k+=1; news.append(f"{n}.{k}"); op=False; first=False
            elif m and m[1]=="note":
                q=m[2].partition("|")[0].strip()
                if "continued" not in q: notes.append(f"{n}.{q.split()[0] if q else '*'}")
            elif m and m[1] in("head","date","class","num") and op: ins.append((n,l))
            elif not m or m[1] in("sub","line"): op=True
    return news,notes,ins
PROMPT="""You prepare a volume of original documents (Pentagon Papers, Part {PART}) for an audiobook. The pages are proofread; you write, for one document, what the listener hears before its text: a heading and one opening line, and you decide a few small things. The listener hears every word, so names, numbers and dates must be exactly those of the pages. You get the entry of the study's own list of documents and the pages of the document in our tagged format:

`@new` a document, enclosure, annex or tab starts here; `@num` number of a telegram; `@class` classification; `@head` lines of the heading; `@date` place, date, time; `@route` to whom else it was sent; `@sub` title of a main division, `@line` smaller heading; `@sign` signature; `@note 1 | ...` footnote; `@table` rows of a table; `@hand` corrections by hand; `@left` matter left out. Everything else is body text; `<<` and `>>` mark a paragraph that runs over a page.

Answer with one JSON object and nothing else:

{{"date": "1954-04-05",
 "cut": "the end of the study's entry that only names the source, copied exactly",
 "sumfix": [["wrong", "right"]],
 "parts": [{{"at": "113.1", "kind": "document", "h": "...", "lead": "...", "before": ""}},
           {{"at": "114.1", "kind": "part", "h": "...", "lead": "", "before": ""}},
           {{"at": "115.1", "kind": "same"}}],
 "start": [{{"page": 116, "line": "exact first words of the line", "h": "...", "lead": ""}}],
 "notes": [{{"at": "114.1", "do": "keep"}}],
 "inside": [{{"page": 116, "line": "the whole line with its tag", "text": ""}}],
 "remarks": ["..."]}}

**parts**: one for every `@new` in the pages, in order. The first one is the document itself, "kind": "document". Any other is either a real enclosure, annex, tab, attached paper or covering note, "kind": "part", with a heading of its own; or only the head of a further page or a further section of the same telegram or paper ("SECTION TWO OF FIVE"), "kind": "same": then the text simply runs on.

**start**: a real enclosure, annex, tab or attached paper that begins without an `@new` (rare); otherwise [].

**h**, the heading, without the document's number (the program puts "Document 67." in front) and without marks: short, and only what the document's own pages give: kind and number, from, to, date. The pages decide, not the study's list, which is sometimes wrong about sender, number or date. Surnames; month in full, day, year. Never begin with a bare number. House style:
- Telegram 3710, Dillon in Paris to the Secretary of State, April 5, 1954 (incoming; the sender is the name at the end)
- Telegram 5090, Dulles to the Embassy in London, April 1, 1954 (outgoing); Telegram Tedul 171, Dulles to Smith in Geneva, June 7, 1954
- Memorandum, Joint Chiefs of Staff to the Secretary of Defense, March 5, 1954; Letter, Wilson to Dulles, March 23, 1954
- NSC 5405, United States Objectives and Courses of Action with Respect to Southeast Asia, January 16, 1954; its parts: Note by the Executive Secretary; Statement of policy; Annex A. Title
- National Intelligence Estimate NIE 63-54, Consequences within Indochina of the Fall of Dien Bien Phu, April 30, 1954; SNIE 10-4-54, Communist Reactions to Certain US Courses of Action with Respect to Indochina, June 15, 1954
- NSC 195th Meeting, Report by Mr. Dulles on Geneva and Indo-China, May 6, 1954; Army Position on NSC Action No. 1074-A, undated
- Enclosure. Draft Instructions to the Delegation in Geneva; Tab A. Summary of Section VIII

**lead**, one opening line that says the rest of the document's own heading in natural words and ordinary letters, each piece ending with a full stop, in this order: who to whom (names with offices the first time), kind and number, classification once ("Top secret."), urgency ("Priority.", "Niact."), special address ("Eyes only for the Secretary."), "Reference: ..." only if the text speaks of the reference telegram, "Subject: ...", participants, and last place, date, clock time and "received ...". Not in it: file, control and copy numbers, stamps, "copies to", repeated-to lines, lists of references, typists' initials. Nothing that is not on the pages. "" if a part has no more to say than its heading. Examples:
- Dillon in Paris to the Secretary of State. Telegram 3710. Top secret. Niact, urgent. Eyes only for the Secretary. Paris, April 5, 1954, 1 a.m.; received April 4, 9:43 p.m.
- Dulles to the Embassies in Paris and London. Telegram 3476 to Paris, 5175 to London. Top secret. Eyes only for Dillon and Aldrich. Washington, April 3, 1954, 8:54 p.m.
- Arthur Radford, Joint Chiefs of Staff, to the President. Memorandum. Top secret. Subject: Discussions with General Ely relative to the situation in Indo-China. Washington, D.C., March 24, 1954.
- Robert B. Murphy to the Honorable Robert B. Anderson, Deputy Secretary of Defense, The Pentagon, Washington. Letter. Confidential. May 10, 1954.
- Central Intelligence Agency. National Intelligence Estimate NIE 63-54, Consequences within Indochina of the Fall of Dien Bien Phu. Secret. Submitted by the Director of Central Intelligence; the Intelligence Advisory Committee concurred in it on April 28, 1954.

**before**: one bracketed sentence only if the listener must know something before the text begins (the first page is missing, the copy is an extract or breaks off): "[...]". Otherwise "".

**notes**: every footnote listed below under "To decide". "keep": it says something (a fact, a dissent, an explanation) and is read after its paragraph as it stands; "drop": it only names a source, a page or a document; "lead": the opening line says it; or "text" with "text": the note's own words, shortened or led in by a word or two so that it can be understood when heard.

**inside**: every line listed below under "To decide" that stands in the middle of the text. "text": "" leaves it out (page heads, repeated heads of a section, a second classification, routing); otherwise what the listener should hear there, in ordinary letters.

**cut**: the last sentence or words of the study's entry that only say what kind of paper it is, by whom, to whom and when ("Collins 4448 to Dulles, 9 April 1955."), copied exactly to its end. If the source is woven into the sentence, "".

**sumfix**: only where the study's entry contradicts the pages (a wrong name, number or date) or has a clear typing error; the wrong words copied exactly; otherwise [].

**remarks**: anything the person who joins the volume should know (the list and the page disagree, pages out of order, a page that belongs elsewhere, something missing in the middle). No remark that everything is in order; otherwise []."""
if __name__=="__main__":
    Q=[]; big=0
    for v in PART:
        S=slips(v)
        for k,e,P in docs(v):
            news,notes,ins=ask(v,P,S); txt="\n\n".join(f"=== page {n}\n{slipped(v,n,S).strip()}" for n in P); big=max(big,len(txt.split()))
            u=f"Document {k}. The study's list says:\n{e}\n\nTo decide:\n@new at: {', '.join(news)}\nfootnotes: {', '.join(notes) or 'none'}\nlines in the middle of the text: "+("none" if not ins else "\n"+"\n".join(f"page {n}: {l}" for n,l in ins))+f"\n\nThe pages:\n\n{txt}"
            Q.append({"custom_id":f"{v}__{k}","params":{"model":api.MODEL,"max_tokens":12000,"output_config":{"effort":"high"},"system":[{"type":"text","text":PROMPT.format(PART=PART[v]),"cache_control":{"type":"ephemeral","ttl":"1h"}}],"messages":[{"role":"user","content":u}]}})
    print(len(Q),"documents, longest",big,"words, together",sum(len(q["params"]["messages"][0]["content"].split()) for q in Q))
    for f in ("batches.json","cost.json"):
        if os.path.exists(f): os.remove(f)
    api.send("text plan",Q,.05)
