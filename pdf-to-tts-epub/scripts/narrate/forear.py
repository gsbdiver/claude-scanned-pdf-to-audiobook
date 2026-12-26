"""forear.py [--write] SECTION.md ... -> changes of form for the ear in the sections that are recorded (the book itself is not touched); lists every change, with --write also makes it
first(s):  "on 1 November" is heard as "on one November", "on 2 October" as "onto October", "8 May" as "ate May": "on November 1"
heads(s):  spans of time at the head of an entry: "1 August 1963 - 1 July 1964." -> "From August 1, 1963, to July 1, 1964."
lead(s):   a colon before the first numbered point of a sentence that has a second one
days(s):   a day before a noun, "the 1 April meeting", is heard as "the only April meeting": "the April 1 meeting"
points(s): numbered points inside a sentence get a semicolon before the number ("SVN," (2) to ..." -> "SVN"; (2) to ..."), also before "and (2)" """
import re
MON="January|February|March|April|May|June|July|August|September|October|November|December"
LOG=[]
AB={m[:3]:m for m in MON.split("|")}; AB["Sept"]="September"
def days(s):
    return re.sub(rf"((?:\b[Tt]he |\b[Aa] |\b[Hh]is |\b[Tt]heir |\b[Ii]ts |\b[Tt]his |\bfollowing |'s ))(\d{{1,2}}) ({MON})(?= (?!19\d\d)[A-Za-z])",lambda m:(LOG.append(m[0]),(m[1][:-1]+"n " if m[1].lower()=="a " and m[3][0]=="A" else m[1])+f"{m[3]} {m[2]}")[1],s)
N=r"\((?=(?:[2-9]|1\d|[b-h]|[B-H])\) )"
def points(s):
    f=lambda m:(LOG.append(s[max(0,m.start()-25):m.end()+3]),f"{m[2]}; {m[3] or ''}(")[1]
    s=re.sub(r"(?<=[^\s.;:?!,>])(,)([\"')\]]?) ((?:and |or )?)"+N,f,s)                     # a comma before the number
    return re.sub(r"(?<=[^\s.;:?!,>\"])(?<!both)(,?)([\"')\]]?) (and |or )"+N,f,s)            # "X and (2) Y"
def first(s):
    """"on 1 November" is heard as "on one November" (some day in November), "on 2 October" as "onto October", "on 4 July" as "for July", "on 8 May" as "ate May": "on November 1"; a year of two figures is written out; the dates that open a paragraph (chronology) stay"""
    def f(m):
        if m.start()==0 or s[m.start()-1]=="\n" or s[max(0,m.start()-3):m.start()]=="\n> ": return m[0]
        LOG.append(m[0]); y=m[3]; return f"{AB[m[2][:3]]} {m[1]}"+(f", {y if len(y)==4 else '19'+y}" if y else "")
    A="|".join(sorted(AB,key=len,reverse=True))
    return re.sub(rf"(?<![\d/-])(?<!\d, )(?<!\d and )(?<!\d or )\b([1248]) ({MON}|{A})\b(?:\.? (19\d\d|[56]\d)\b(?![,.]\d))?",f,s)
def heads(s):
    """spans of time at the head of an entry of the chronology: "1 August 1963 - 1 July 1964." -> "From August 1, 1963, to July 1, 1964."; "1-2 April 1965." -> "April 1 and 2, 1965.\""""
    s=re.sub(rf"(?m)^(\d{{1,2}}) ({MON}) (19\d\d) ?(?:-|--|to) ?(\d{{1,2}}) ({MON}) (19\d\d)\.",lambda m:(LOG.append(m[0]),f"From {m[2]} {m[1]}, {m[3]}, to {m[5]} {m[4]}, {m[6]}.")[1],s)
    s=re.sub(rf"(?m)^(\d{{1,2}}) ({MON}) ?(?:-|--|to) ?(\d{{1,2}}) ({MON}) (19\d\d)\.",lambda m:(LOG.append(m[0]),f"From {m[2]} {m[1]} to {m[4]} {m[3]}, {m[5]}.")[1],s)
    return re.sub(rf"(?m)^([1248])-(\d{{1,2}}) ({MON}) (19\d\d)\.",lambda m:(LOG.append(m[0]),f"{m[3]} {m[1]} {'and' if int(m[2])==int(m[1])+1 else 'to'} {m[2]}, {m[4]}.")[1],s)
def lead(s):
    """a colon before the first numbered point of a sentence that has a second one: "with (1) additional" is heard as "with one additional\""""
    def par(b):
        if not re.search(r"\(2\) ",b): return b
        return re.sub(r"(?<=[^\s.;:?!,>\"(])([\"']?) \((?=1\) [^)]*?\(2\) )",lambda m:(LOG.append(b[max(0,m.start()-25):m.end()+3]),f"{m[1]}: (")[1],b)
    return "\n\n".join(par(b) for b in s.split("\n\n"))
def forear(s): return lead(points(first(days(heads(s)))))
if __name__=="__main__":
    import sys
    for f in sys.argv[1:]:
        if f=="--write": continue
        t=open(f,encoding="utf-8").read(); LOG.clear(); u=forear(t)
        for x in LOG: print(f,"|",x.replace("\n"," / "))
        if "--write" in sys.argv and u!=t: open(f,"w",encoding="utf-8").write(u)
