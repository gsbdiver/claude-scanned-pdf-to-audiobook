"""The small script one volume needs on top of kitjoin.py and asm.py (Pentagon Papers IV.A.2): headings, notes, maps. Paths are those of that run."""
import re,sys,io,contextlib
ARG=sys.argv[1:]; sys.argv=["x","IV-A-2"]
with contextlib.redirect_stdout(io.StringIO()): exec(open("j41.py").read())
from asm import *
FIG={p:"[Figure: "+re.fullmatch(r"\[\[FIGURE: (.*?)\]\]",b,re.S)[1]+"]" for p,b in B if b.startswith("[[FIGURE")}
L=[]
for i,(p,b) in enumerate(B):
    if b.startswith("[[FIGURE"): continue
    if p==4 and b.startswith("## IV. A. 2."): continue
    L.append((p,b))
    if b.startswith("(1) French-Viet Minh areas of control"): at=len(L)
# the maps go after the list in which they are named
j=at
while re.match(r"\(\d\) ",L[j][1]): j+=1
L[j:j]=[(q,FIG[q]) for q in (10,9,11,8,12)]
L.insert(next(i for i,(p,b) in enumerate(L) if p==13),(13,"## IV. A. 2. AID FOR FRANCE IN INDOCHINA, 1950-1954"))
body,N=take_notes(L,lambda b:"FOOTNOTES" in b); print({s:len(n) for s,n in N.items()})
pick={"IV. A. 2.":{"1":["Department of State Circular to certain American diplomatic and consular officers, January 23, 1946. "],"10":["Cf. "],
"13":[" Department of State, Memorandum for the President from the Secretary, subject \"U.S. Recognition of Vietnam, Laos and Cambodia,\" February 2, 1950."],"14":True,"15":[" Memoirs of Harry S. Truman, Volume 2, p. 380."],"16":True,
"21":["NIE 5, p. 2. "," (pp. 228-229)"],"25":"See the Department of State's telegram to Saigon of January 20, 1950, personal for Jessup from Butterworth: \"...marked opposition has been encountered which demonstrates at least that Bao Dai's popular support has not yet widened.\"",
"31":[" Draft memorandum to the President, \"Allocation of Funds to Provide Military Assistance to Thailand and Indochina Under Section 303 of Mutual Defense Assistance Act,\" March 6, 1950 (TS)."],
"40":[" Memorandum for the Secretary of Defense from the Joint Secretaries, October 18, 1950 (TS)."],"46":["OCMH TS-64-7-1, pp. 36, 47-48. "],"48":["Cf., informal memorandum from Mr. Max Lehrer to General Bonesteel of April 21, 1954: "],
"51":[" (Memorandum from General Trapnell, OSD files, March 31, 1953)"],"52":[" (TS)"," (Comments by Army Attache, Saigon, November 24, 1953 (S))"],
"53":[" Memorandum for the Secretary of Defense from the Joint Chiefs of Staff, Subject: \"Defense of Southeast Asia in the Event of Loss of Indochina to the Communists,\" May 21, 1954 (TS)."],
"54":["Cf., the reports of General O'Daniel following his three missions to Indochina. "," (Progress Report on Military Situation in Indochina as of November 19, 1953 (TS).)"," (Report of U.S. Special Mission to Indochina, February 5, 1954 (TS))"],
"55":[" Memorandum for the Secretary of Defense, Subject: Indochina, May 19, 1954 (TS). See also Note 53."]}}
L=place_notes(body,N,pick)
L=[(p,b.replace("[Note: \"This [attached] report","[Note: Max Lehrer wrote to General Bonesteel in an informal memorandum of April 21, 1954: \"This [attached] report").replace("[Note: McCarran bill","[Note: Compare the McCarran bill")) for p,b in L]
HEAD='''# Aid for France in Indochina, 1950-1954

*Part IV.A.2 of the Pentagon Papers, the Defense Department's internal history of the Vietnam War, on the decision of the spring of 1950 to give military and economic aid to France and the three Associated States, what Washington knew and believed when it decided, and what the aid of the next four years achieved. The maps, which the original bound in front of the study, are described where the text refers to them.*'''
if __name__=="__main__":
    s=write(L,"4.A.2.md",HEAD)
    for x in ("[[","]]","<<",">>","{"," | ","SECRET","Ibid"," ,"," .","(TS","(S)"):
        for m in list(re.finditer(re.escape(x),s))[:6]: print(x,"|",s[max(0,m.start()-60):m.end()+60].replace("\n"," / "))
    if "notes" in ARG:
        for p,b in L:
            if b.startswith(("[Note","## ","### ","[Figure")): print(p,b[:700])
