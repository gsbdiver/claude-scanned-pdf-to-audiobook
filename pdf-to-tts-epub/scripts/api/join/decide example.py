# decisions of whoever joined V.B.3 III, IV and V.B.4 (read by mkbook.py): T = page texts, ed(page, old, new) changes one place
DEC={v:{} for v in ("V-B-3c","V-B-3d","V-B-4-Book-I","V-B-4-Book-II")}
EVERY=[]
def goes_on(T,n):
    """the last paragraph of page n goes on although it ends with a full stop"""
    L=T[n].rstrip().split("\n"); i=len(L)-1
    while i>=0 and (not L[i].strip() or L[i].startswith("@")): i-=1
    if not L[i].endswith(">>"): L[i]+=">>"
    T[n]="\n".join(L)
GAP="[Here {} missing in the study's copy.]"; END="[Here the study's copy breaks off.]"
# ---------------------------------------------------------------- V.B.3 Volume III
def p3c(T,ed):
    goes_on(T,54); goes_on(T,158); goes_on(T,309)
    ed(88,"\nManila.\n","\n@left Manila.\n"); ed(115,"\nSigned -","\n@left Signed -")
    ed(161,"@left 6. Though course","6. Though course>>"); ed(177,"<<of French. French had","French had"); ed(310,"<<is a chance but with Diem","<<but with Diem")
    ed(170,"[Remark by hand below, with a line drawn","@left [Remark by hand below, with a line drawn")
    i=T[193].index("\n"); T[193]="[In the study's copy subparagraph c is crossed out by hand, with the remark: \"Superseded by NSC 5704/1\".]"+T[193][i:]
    L=T[196].split("\n"); L=[("[In the study's copy the first page of this annex is crossed out by hand, with the remark: \"See 5612/1\".]" if l.startswith("[Remark by hand") else l) for l in L]; T[196]="\n".join(L)
    ed(180,"NSC Action No. 1292-b. and:>>","NSC Action No. 1292-b, and:")
    ed(204,"or conveyed to the governments concerned. The Secretary indicated his approval of this general line or approach. and that the program would be subject to discontinuance at any time, as at present.","or conveyed to the governments concerned and that the program would be subject to discontinuance at any time, as at present. The Secretary indicated his approval of this general line or approach.")
    L=T[204].split("\n"); T[204]="\n".join("@left "+l if l.startswith(("[Written in by hand in the margin","Disapproved [blank]")) else "[The line \"Approved\" has a mark by hand; at the foot of the page stands the remark: \"approved in draft\".]" if l.startswith("Approved [Marked") else "@left "+l if l.startswith("[Remark by hand at the foot") else l for l in L)
    ed(234,"[Written in by hand at the head of the page","@left [Written in by hand at the head of the page")
    ed(331,"11 July 1955, ISA I-13934/5, A.C. Davis\"]","11 July 1955\", signed A. C. Davis.]")
    ed(259,"I said I did not>>","I said I did not [believe ...]\n\n[The rest of section two and the beginning of section three are missing in the study's copy.]"); ed(260,"<<had no connection","... had no connection"); ed(260,"my trip to Washington.>>","my trip to Washington.\n\n"+END)
    ed(342,"including the Lao Dong, which>>","including the Lao Dong, which ...\n\n"+END)
    ed(355,"@line Footnotes.\n\n@note 1 | CINCPACFLT","Footnote 1 to these figures. CINCPACFLT"); T[356]=T[356].replace("@note 1/ continued | ","")
_p3c=p3c
def p3c(T,ed):
    _p3c(T,ed); ed(338,"as indicated in subparagraph 1 c above.{*}","as indicated in subparagraph 1 c above."); T[338]=T[338].replace("@note * | J.C.S. 1992/464","@left J.C.S. 1992/464")
DEC["V-B-3c"].update(pre=p3c,plan={185:{"date":"1954-07-21"}},
 at={"76.1":{"h":"NSC 5429/2, Review of U.S. Policy in the Far East, August 20, 1954","lead":"National Security Council. Statement of Policy NSC 5429/2, on Review of U.S. Policy in the Far East. Top secret. August 20, 1954."},
     "125.1":{"h":"Telegram Tedul 11, Hoover to the Secretary of State in Paris, October 21, 1954"},
     "258.1":{"before":"[The study's copy has only parts of sections two and three of this telegram. It begins with paragraph 6.]"},
     "392.1":{"h":"Covering memorandum to Document 266, the Assistant Secretary of Defense (ISA) to the Secretary of Defense, January 25, 1956"}},
 lev={(367,"C. Agenda Item E"):"line",(368,"D. Agenda Item F"):"line",(371,"E. Agenda Item G"):"line",(382,"G. Possible threat"):"line",(382,"H. Summary report"):"line"})
# ---------------------------------------------------------------- V.B.3 Volume IV
def p3d(T,ed):
    # NSC 5809: sheets with proposed revisions stand between the pages of the statement; they follow it here
    u=T[87].split("\n\nPage 9. Immediately",1); a=u[0].replace("[This sentence begins on an earlier page.]\n\n> to Communist","<<to Communist"); assert a.startswith("<<to Communist"),a[:80]
    b=T[93].split("\n\n",1); rev=["Page 2, paragraph 3-c. "+T[77].split("Page 2, par. 3-c. ",1)[1],"Page 7, paragraph 22-a. "+T[83].split("Page 7, par. 22-a. ",1)[1],"[Proposal of the office of the Joint Chiefs of Staff:] "+T[86][T[86].index("Page 8. Add"):],"Page 9. Immediately"+u[1],b[1]]
    T[77]="@left [moved behind the statement]"; T[83]="@left [moved behind the statement]"; T[86]="@left [moved behind the statement]"; T[87]=a; T[93]=b[0]
    T[94]=T[94].rstrip()+"\n\n@new\n\n"+"\n\n".join(rev)
    T[94]="\n".join("@left "+l if l.startswith("[Written in by hand over \"with\"") else l for l in T[94].split("\n"))
    T[94]=T[94].replace("@note * | CIA proposal.","[Proposal of the CIA.]")
    ed(106,"<<support are likely","[Here pages are missing in the study's copy; the text resumes in the section on Thailand.]\n\n... support are likely")
    goes_on(T,117); ed(119,"<<themselves have not","[Here a page is missing in the study's copy.]\n\n... themselves have not")
    ed(143,"@table Military Assistance | Programs","@line Pipeline analysis, Mutual Security Program, in millions of dollars.\n\n@table Military Assistance | Programs")
    for n in (152,203,257,260,303): T[n]="\n".join("@left "+l if l.startswith(("[Remark by hand","[Written in by hand")) else l for l in T[n].split("\n"))
    ed(157,"the prestige of the gov->>","the prestige of the government ...\n\n"+END)
    ed(202,"<<1952 constitution","[Here pages are missing in the study's copy; the text resumes in the section on Thailand.]\n\n... 1952 constitution"); goes_on(T,231)
    ed(273,"Minimum Needs for Psychological Warfare","@left Minimum Needs for Psychological Warfare")
    ed(276,"methods of repression and>>","methods of repression and ...\n\n[The end of this sentence is missing in the study's copy.]")
    ed(283,"[Remark by hand at the head of the page, with a line drawn to \"public hearings\": \"We advised agst\", and below it: \"unlikely\"]","[Remark by hand, with a line drawn to \"public hearings\": \"We advised against\", and below it: \"unlikely\".]"); ed(283,"[Remark by hand in the margin: \"New\"]","",2)
    ed(290,"Pencilled Note:\n\nParsons pushing the panic button again?\n\n@sign S/S","[Pencilled note under the telegram, signed \"S/S\": \"Parsons pushing the panic button again?\"]")
    ed(322,"prohibits required training to adequately>>","prohibits required training to adequately counter either external or internal aggression. c. Additionally, the force increase will provide the long needed balance between combat and logistic support."); ed(323,"<<counter either external or internal aggression.\n\nc. Additionally, the force increase will provide the long needed balance between combat and logistic support.\n\n","")
    ed(113,"[immediate and] ",""); ed(113,"[hot] ",""); ed(114,"[immediate and] ",""); ed(114,"[\"hot pursuit\"] ","")
DEC["V-B-3d"].update(pre=p3d,pages={285:[146],286:[145],313:[311,312,313,314],314:[315,316,317,318,319]},swap=[(285,286)],
 more={281:[{"at":"94.1","kind":"part","h":"Proposed revisions to NSC 5809","lead":"","before":"[These proposals stand on sheets bound between the pages of the statement in the study's copy.]"}],
       314:[{"at":"315.1","kind":"document","h":"Foreign Service Despatch 264, Embassy in Saigon to the Department of State, December 27, 1960","lead":"The American Embassy in Saigon to the Department of State. Foreign Service despatch 264. Reference: Saigon's telegram 1216, December 24, 1960. Subject: Memorandum handed to President Diem on liberalization. December 27, 1960."}]},
 at={"77.1":{"kind":"none"},"86.1":{"kind":"none"},"76.1":{"before":""},"95.1":{"before":""},"152.1":{"before":""},"198.1":{"before":""},"281.1":{"before":""},"315.1":{"kind":"none"},
     "316.1":{"kind":"part","h":"Enclosure 1. Memorandum handed to President Diem, December 23, 1960","lead":"Secret.","before":""},
     "278.1":{},"63.1":{"h":"Record of a Meeting between President Diem and Deputy Secretary of Defense Quarles, May 10, 1957"}},
 plan={317:{"date":"1961-01-19"},314:{"date":"1960-12-27"},278:{"date":"1957-05-15"}},
 lev={(96,"B. Major operating"):"line",(102,"B. Major operating"):"line",(136,"Burma"):"line",(157,"E. Outlook"):"line",(183,"D. U.S. role"):"line",(186,"II. Military"):"line",(188,"III. Economic"):"line",(190,"E. Objectives"):"line",(191,"F. Policy guidance"):"line",(194,"II. Military"):"line",(195,"III. Economic"):"line",(197,"IV. Informational"):"line",(225,"D. Other Recent"):"line",(226,"E. DRV"):"line",(255,"Laos"):"line",(256,"Thailand"):"line",(174,"General considerations"):"line"})
# ---------------------------------------------------------------- V.B.4 Book I
def lines_left(T,n,*starts):
    H=[i for i,l in enumerate(T[n].split("\n")) if l.startswith(starts)]; L=T[n].split("\n")
    assert H,(n,starts)
    for i in H: L[i]="@left "+L[i]
    T[n]="\n".join(L)
def line_new(T,n,start,new):
    L=T[n].split("\n"); H=[i for i,l in enumerate(L) if l.startswith(start)]; assert len(H)==1,(n,start,len(H)); L[H[0]]=new; T[n]="\n".join(L)
def p41(T,ed):
    for n in (148,205,235,263): goes_on(T,n)
    ed(223,"such fields as agricultural and health education>>","such fields as agricultural and health education.")
    line_new(T,52,"[Written in by hand to the right","[Written in by hand to the right of the table: two more columns, cut off at the edge of the page.]")
    lines_left(T,72,"[Remark by hand in the margin beside this paragraph"); lines_left(T,117,"[Written by hand over the typed"); lines_left(T,132,"[Written in by hand after"); lines_left(T,367,"[Remark by hand in the margin"); lines_left(T,408,"[Written in by hand"); lines_left(T,425,"[Written in by hand"); lines_left(T,428,"[Changed by hand"); lines_left(T,75,"[Written in by hand above the \"S\"")
    line_new(T,74,"[Written in by hand after \"into South Vietnam.\"","[Written in by hand after \"into South Vietnam.\": about five words that cannot be read.]")
    line_new(T,75,"[Remark by hand in the margin","[Remark by hand in the margin: \"a. change; b. interpret unilaterally\".]")
    line_new(T,78,"[Written in by hand after \"program\"","[Changed by hand: \"USIS\" and \"in South Vietnam\" are put in brackets; written in after \"bi-national centers\": \"so that they can serve as\".]")
    line_new(T,171,"[Remark by hand in the right margin","[Remark by hand in the margin, hardly legible: \"U.S. personnel: 76 in all\".]")
    line_new(T,173,"[Changed by hand","[Changed by hand: \"U.S. Air Force\" before \"means\" is struck out.]")
    line_new(T,203,"[Remark by hand","[Remark by hand at the head of the page: \"To Mr. Gilpatric. Ros, please ask General Lansdale to monitor. RMcN.\"]")
    line_new(T,207,"[Remark by hand","[Remark by hand at the foot of the page: \"Present FY 1962 MAP planned for VN is $140 million. I suspect the supporting assistance, which comes out of the economic aid account, would be more serious.\" The rest cannot be read.]")
    T[318]=re.sub(r"\[\[unreadable: about 10 words\]\]","[about ten words cannot be read here]",T[318])
    T[365]=re.sub(r"\[\[unreadable: about 7 lines\]\]\n\n\[\[unreadable: about 4 lines\]\]","[After this about eleven lines cannot be read in this copy.]",T[365])
    i=T[333].index("1. SEATO forces may"); T[333]="@sub Rules of engagement\n\n"+T[333][i:]
    ed(377,"<<command or, perhaps","<<or, perhaps"); ed(249,"\n30. | 1,000.","\n@table 30. | 1,000.")
    for n in (351,352):
        if n in T: T[n]=T[n].replace("Kilpatric","Gilpatric")
DEC["V-B-4-Book-I"].update(pre=p41,pages={22:[n for n in range(207,256) if n not in (222,223,224)][:15]+[222,224,223]+[n for n in range(225,256)]},
 at={"333.1":{"kind":"none"},"360.1":{"before":""},"167.1":{"lead":"A Program of Action to Prevent Communist Domination of South Vietnam. Draft. Top secret, sensitive. May 6, 1961."},"351.1":{"h":"Memorandum for Record, Gilpatric, October 11, 1961","lead":"Roswell Gilpatric, Deputy Secretary of Defense. Memorandum for record. Subject: South Vietnam. Washington, D.C., October 11, 1961."}},
 lev={(84,"8. Follow on"):"line",(85,"9. Organizational"):"line",(315,"B. Domestic"):"line",(317,"D. Foreign"):"line",(391,"7. The need"):"sub",(391,"8. Initial"):"sub"})
# ---------------------------------------------------------------- V.B.4 Book II
def p42(T,ed):
    for n in (37,56,89,117,159): goes_on(T,n)
    ed(34,"On its part the US would immediately>>","On its part the US would immediately:")
    lines_left(T,35,"[Written in by hand above \"Overlay"); lines_left(T,55,"[Written in by hand after \"Attachment\""); lines_left(T,128,"[Corrected by hand"); lines_left(T,151,"[Remark by hand"); lines_left(T,198,"[Struck through by hand")
DEC["V-B-4-Book-II"].update(pre=p42,
 at={"48.1":{},"138.1":{"h":"Telegram 243, State Department to Lodge in Saigon, August 24, 1963","lead":"The State Department to Ambassador Lodge in Saigon. Telegram 243. The copy bears no date; the study's list dates it August 24, 1963."},
     "140.1":{"h":"Telegram 272, State Department to Lodge and Harkins, August 29, 1963","before":"","lead":"The State Department to Lodge and Harkins. Telegram 272. Reference: Saigon telegram 375. The copy bears no date; the study's list dates it August 29, 1963."}},
 lev={(75,"B."):"line",(77,"C."):"line",(78,"D."):"line",(95,"B. Viet Cong"):"line",(121,"D. Political"):"line"})
# ---------------------------------------------------------------- capitals of the typists to ordinary letters, all four volumes
def ev(a,b): EVERY.append([a,b])
for a in "DEPTEL TOSEC REFTEL SECTO DULTE TEDUL".split(): ev(r"\b"+a+r"(s?)\b",a.capitalize()+r"\1")
ev(r"\bEMBTELs\b","Embtels"); ev(r"\bEMBTEL\b","Embtel"); ev(r"\bseparate EPTEL\b","separate Deptel")
ev(r"\bPAREN (.*?) UNPAREN\b",r"(\1)"); ev(r"\bUNQUOTE\b","unquote"); ev(r"(?m)^QUOTE:? ","Quote: "); ev(r"\bQUOTE\b","quote")
ev(r"\bCAS SAIGON\b","CAS Saigon"); ev(r"\bSAIGON(?= \d|\.)","Saigon")
for a in ["Director of Central Intelligence","Intelligence Advisory Committee","United States Intelligence Board","Seventh Fleet","Able Mable","Pipestem","Jungle Jim","Signature authenticated by"]: ev(r"\b"+a.upper().replace(" ",r"\s")+r"\b",a)
for a in ["Subconclusion","Reasons","Reason","Special notes","Note","Status","Force","Equipment","Cost","Schedule of execution","Personnel","General","Problem of the sects","U.S. relations with French in Vietnam","Prime Minister Diem","Progress in implementing seven-point program","Seven-point program","Purpose of Collins mission","Post-Geneva crisis in Vietnam"]: ev(r"\b"+re.escape(a.upper())+r"(?=[:.])",a)
for a in "Afghanistan Sinkiang India Russia Iran Pakistan Hindukush Paigha Shibar Kabul Herat Meshed Kandhar Zahidan Laos Vietnam Cambodia Diem Dong Thanh Parkes Giap Williams Khanh Truan".split(): ev(r"\b"+a.upper()+r"\b",a)
ev(r"\bWEST Pakistan\b","West Pakistan"); ev(r"\bKHYBER PASS -- KHOJAK PASS\b","Khyber Pass -- Khojak Pass"); ev(r"\bTABS (?=[A-Z]\b)","Tabs "); ev(r"\bTAB (?=[A-Z]\b)","Tab "); ev(r"\bPART (?=[IVX]+\b)","Part ")
ev(r"\bWE DO NOT HAVE EITHER TO APPEASE COMMUNIST CHINA(?= OR| \()","We do not have either to appease Communist China"); ev(r"\bOR TO DESTROY IT\b","or to destroy it"); ev(r"\(ALTERNATIVE (?=\")","(Alternative "); ev(r"\bCOMMUNIST CHINA\b","Communist China")
for a in ["OBJECTIVES","OBJECTIVE","FIRST","SECOND","MUST","OUTFIT","COMMERCIAL"]: ev(r"\b"+a+r"\b(?![:.]| [A-Z]{3})",a.lower())
ev(r"\bADMIN(?= CINCPAC)","Admin"); ev(r"\bCONFIDENTIAL(?=:)","confidential"); ev(r"\bUNCLASS(?= DEF)","Unclass"); ev(r"(?m)^\(SIGNED\) ?",""); ev(r"(?m)^SIGNED, ","")
TAIL="The summary under each heading is the study's own, taken from that list. Remarks in brackets are not part of the documents: they say what somebody wrote on the page by hand, what a table shows, or what is missing in the study's copy. Only a remark that begins with the word Note belongs to the document itself: it is a footnote of the original."
HEAD="of the Pentagon Papers, the Defense Department's internal history of the Vietnam War,"
DEC["V-B-3c"]["intro"]=f"Part V.B.3 {HEAD} third of four volumes: eighty-four documents on Indochina from the weeks after the Geneva Accords of July 1954 to March 1956, in order of date. They bear the numbers 185 to 268 in the study's list of documents. {TAIL}"
DEC["V-B-3d"]["intro"]=f"Part V.B.3 {HEAD} last of four volumes: forty-nine documents on Vietnam, Laos and Southeast Asia from May 1956 to January 19, 1961, when President Eisenhower met with President-elect Kennedy on the day before the inauguration, in order of date. They bear the numbers 269 to 317 in the study's list of documents. {TAIL}"
DEC["V-B-4-Book-I"]["intro"]=f"Part V.B.4 {HEAD} first of two books: fifty-four documents from the first year of the Kennedy administration, January to December 1961, in order of date. They bear the numbers 1 to 54 in the study's list of documents. {TAIL}"
DEC["V-B-4-Book-II"]["intro"]=f"Part V.B.4 {HEAD} second of two books: forty-one documents from the Kennedy administration, January 1962 to October 30, 1963, two days before the coup against President Ngo Dinh Diem, in order of date. They bear the numbers 55 to 95 in the study's list of documents. {TAIL}"
_p42=DEC["V-B-4-Book-II"]["pre"]
def p42b(T,ed):
    _p42(T,ed); T[182]=T[182].replace("<<Third","Third"); ed(207,"<<we do not believe that","<<[Thus] we do not believe that")
    T[181]=re.sub(r"(during the past year or)(>>)?",r"\1 ...\n\n[The end of this sentence is missing in the study's copy.]",T[181],count=1)
DEC["V-B-4-Book-II"]["pre"]=p42b

ev(r"\bOUTFIT\b","outfit")
# ---------------------------------------------------------------- small places found by stray.py
_p3c2=DEC["V-B-3c"]["pre"]
def p3c_b(T,ed):
    _p3c2(T,ed)
    T[309]=T[309].replace("there is a chance.>>","there is a chance>>")
    for n in T:
        if "scale. sects have" in T[n]: T[n]=T[n].replace("scale. sects have","scale. Sects have").replace("\n\nsects play","\n\nSects play").replace("towards sects. sects should","towards sects. Sects should")
        if "Binh Xuyen. possible to assist" in T[n]: T[n]=T[n].replace("Binh Xuyen. possible to assist","Binh Xuyen. Possible to assist")
DEC["V-B-3c"]["pre"]=p3c_b
_p3d2=DEC["V-B-3d"]["pre"]
def p3d_b(T,ed):
    _p3d2(T,ed); ed(133,"over [[unreadable: 1 number]] Soviet films","over [a number lost at the edge of the page] Soviet films")
DEC["V-B-3d"]["pre"]=p3d_b
_p412=DEC["V-B-4-Book-I"]["pre"]
def p41_b(T,ed):
    _p412(T,ed); T[247]=T[247].replace("\n: Agriculture\n\n: Industry\n\n: Public works","\nAgriculture\n\nIndustry\n\nPublic works")
DEC["V-B-4-Book-I"]["pre"]=p41_b
ev(r"(?<=control them\. )unquote\.","Unquote."); ev(r"South Viet- Nam","South Viet-Nam"); ev(r"\bsemi- covert","semi-covert"); ev(r'"Costs\."\.','"Costs."'); ev(r"in the power hier-(?=\n)","in the power hier[archy] ...")
ev(r"\[Note: Note: ","[Note: ")
ev(r"(?m)^\([Ss]igned\) ?",""); ev(r"(?m)^Signed - ?",""); ev(r"(?m)^Haydn Williams, Acting Assistant Secretary\n\n(?=Problem:)","")
