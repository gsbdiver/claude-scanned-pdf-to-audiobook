#!/usr/bin/env python3
"""make_script.py OUT.json SECTION.md [SECTION.md ...]

Turns the sections of a book (Markdown text, "# " headings, paragraphs separated by blank lines) into a narration script: phrases
in the voice's sound alphabet with the pauses between them. Prints the number of sounds per section (about 14.5 a second).
Needs misaki, espeakng-loader, spacy en_core_web_sm, num2words. say.py and sentences.py must be beside it; run it in the working
directory, where a say_project.py with the project's own acronyms and names may lie.

It also puts right what is good on the page and bad for the ear (each one is printed):
  a list letter or number at the head of a phrase ("Two. Casualties.", "C. Military.") becomes a phrase of its own: in one breath "C. Casualties" is heard "See Casualties"
    (tried with 32 letters and numbers before 4 titles: 60 of 128 wrong in one breath, 5 of 128 apart, nearly all of these the letter E, which therefore stays with its words)
  a note between a colon and the quotation that belongs to it goes behind the quotation
  a sentence that runs on into its quotation is read as one
split.txt (optional, one phrase a line, * at the end = any phrase that begins so): more phrases to part after their first word ("Memorandum. Secret. Subject: ...").
"""
import json, os, re, sys
import say as S
from say import say,plain
from everyday import LOST
import sentences as T
x=T.pieces(say("A. NSAM 288 and B. the GVN is."))[0]; assert "ˈA. ˈɛnsˌæm tˈu ˈATiˌAt" in x and "ʤˌivˌiˈɛn ɪz" in x, "sounds land on the wrong words: "+x
SPLIT=[l for l in open("split.txt",encoding="utf-8").read().split("\n") if l] if os.path.exists("split.txt") else []; USED=set()
NUM,LABEL=T.NUM,T.LAB
ORDINAL=re.compile(r"((?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth)[.]) (?=\S)")
NUMB=re.compile(rf"(?i)(?:{NUM}|hundred)\b")
ALONE={"sˈɪks":"sˈɪks…"}                                  # "six." spoken alone is heard "Ziggs", with dots it is right
ONEBREATH="ˈi."                                           # "E." is the one letter that is wrong apart ("Lee", 11 of 11) and right in one breath with its words (10 of 11)
def label(p,H):
    """the list letter or number at the head of the phrase p, when it must stand alone"""
    m=LABEL.match(p) or (ORDINAL.match(p) if H else None)
    if m: return m[1]
    for l in SPLIT:
        if p==l or l[-1]=="*" and p.startswith(l[:-1]):
            m=re.match(r"([^.:]{1,40}[.:]) (?=\S)",p)
            if m: USED.add(l); return m[1]
def speak(s,H,ev):
    """one sentence: its pieces, the label apart"""
    P=T.pieces(s); p=plain(s)
    for _ in "123":
        w=label(p,H); m=re.match(r"[^.:]*[.:]\s+",P[0]) if w else None
        if not m or m.end()>=len(P[0]) or len(P[0][:m.end()].split())!=len(w.split()): break                       # the sound must have the same words as the label
        x=m[0].strip()
        if x==ONEBREATH:                                                                                               # "E. The enemy ..." stays whole; "E. 1. React" is "E. One." and "React"
            r=p[len(w):].strip(); v=label(r,H); m2=re.match(r"[^.:]*[.:]\s+",P[0][m.end():]) if v else None
            if not m2 or m.end()+m2.end()>=len(P[0]): break
            ev+=[["p",x+" "+m2[0].strip(),w+" "+v],["s",.35 if H else .3,""]]; p=r[len(v):].strip(); P[0]=P[0][m.end()+m2.end():]; continue
        k=re.match(r"(?:.* )?(\S+?)[.:]$",x); p=p[len(w):].strip()
        ev+=[["p",ALONE.get(x[:-1],x),w],["s",.45 if NUMB.match(p) else .35 if H else .3,""]]; P[0]=P[0][m.end():]                              # "Two. Three battalions" was heard "23 battalions"
    for i,q in enumerate(P): ev+=[["p",q,p if i==0 else ""],["s",.12,""]]
    ev[-1][1]=.32
if __name__=="__main__":
    files=sys.argv[2:]; out=[]; print("a book on Vietnam: its names get their own sounds" if S.about("\n".join(open(f,encoding="utf-8").read() for f in files)) else "not a book on Vietnam: only the general rules (VIETNAM = True in say_project.py changes that)")
    T.scan([x.strip() for f in files for x in open(f,encoding="utf-8").read().split("\n\n")])
    for f in files:
        ev=[["s",.4,""]]; was=0; B=[x.strip() for x in open(f,encoding="utf-8").read().split("\n\n") if x.strip()]
        B=T.behind(T.letters(T.answers(B)),f)
        k=0; J=set()                                                                                                  # "He said the palace was / > under heavy mortar fire": the sentence runs on into the quotation, so no long pause between them
        while k+1<len(B):
            if not B[k].startswith(("#","> ","[")) and re.search(r"[A-Za-z,]$",B[k]) and re.match(r"> [\"'(]*(?:\.{3,})?\s*(?:[a-z]|U\.S\. [a-z])",B[k+1]):
                B[k:k+2]=[B[k]+" "+re.sub(r"^> [\"']?(?:\.{3,})?\s*","",B[k+1])]; J.add(k); print("runs on into its quotation:",f,"|",B[k][:60],"...")
            k+=1
        for j,b in enumerate(B):
            lead=j not in J and not b.startswith("> ") and j+1<len(B) and B[j+1].startswith("> ")                      # "The Chiefs argued that..." before a quoted document
            H=b.startswith("#"); q=1 if b.startswith("> ") else 2 if b.startswith(("[Note:","[Note, continued:")) else 0; b=re.sub(r"^> ","",b)
            more=j+1<len(B) and B[j+1].startswith("[Note, continued:")
            if q==2 and (more or b.startswith("[Note, continued:")):                                                  # a note of several paragraphs: "Note:" once, "End of note." once
                b=("Note: " if b.startswith("[Note:") else "")+re.sub(r"\]$","",re.sub(r"^\[Note(?:, continued)?: *","",b))+("" if more else " End of note.")
            t=say(T.head(b) if H else b)
            if re.fullmatch(r"[-.*_\s]+",b) and len(ev)>1: ev[-1][1]=max(ev[-1][1],1.5)                               # a break in the text ("---"), or a row of dots or stars that stands alone, is a longer silence
            if not re.search(r"[A-Za-z]",t): continue
            t=re.sub(r"(?<=[?!]),$","",t); t=t if lead and re.search(r"(?:\.{2,}|--|-|:|,)[\"')\]]*\s*$",b) else re.sub(r",$",".",t)       # a paragraph that ends in dots: the voice comes down, unless it leads into a quotation
            if not lead and re.search(r"[A-Za-z0-9)]$",t) and not re.search(r"\b(?:and|or|but|that|to|of|the|by|with)$",t): t+="."          # a signature or a line without a full stop: the voice comes down ("Cordell Hull" was heard as "Cordell Ho")
            if q!=was and not H and len(ev)>1: ev[-1][1]=max(ev[-1][1],1.25)                                          # a longer breath where a quoted document or a foot note starts or ends
            was=1 if j in J else q
            if H: ev.append(["s",.7,""])
            for s in T.sents(t): speak(s,H,ev)
            ev[-1][1]=1.0 if H else .75
        out.append([re.sub(r".*/|\.md$","",f),ev])
    json.dump(out,open(sys.argv[1],"w",encoding="utf-8"),ensure_ascii=False)
    if T.PUT: open("breaths.txt","w",encoding="utf-8").write("\n".join(T.PUT)+"\n"); print(len(T.PUT),"breaths put in, see breaths.txt")
    if LOST: print("LEFT OUT, in letters the voice cannot read:"," | ".join(dict.fromkeys(LOST)))
    for w,s in dict.fromkeys(T.UNPLACED): print("NO PLACE for the sound of",repr(w),"in:",s[:160],"-- give SOUNDS the whole word, or change the print")
    if set(SPLIT)-USED: print("lines of split.txt that fit nothing:",sorted(set(SPLIT)-USED))
    print(sys.argv[1],[(n,sum(len(e[1]) for e in ev if e[0]=="p")) for n,ev in out])
