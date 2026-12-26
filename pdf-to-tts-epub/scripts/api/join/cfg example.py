def r(s):
    o=[]
    for x in s.split(","): a,_,b=x.partition("-"); o+=range(int(a),int(b or a)+1)
    return o
T=[r"IV\. ?[BC]\. ?\d\.?(?: ?[a-c]\.?)?",r"VOLUME I{1,3}",r"U\.S\. GROUND STRATEGY AND FORCE DEPLOYMENTS,? 1965 -+ 1967",r"MARCH - JULY 1965",r"PHASE I IN THE BUILD-UP OF U\. S\. FORCES.*",r"THE ADVISORY BUILD-UP, 1961-67",r"U\. S\. PROGRAMS IN SOUTH VIETNAM.*",r"NSAM 273 - NSAM 288.*",r"MILITARY PRESSURES AGAINST (?:NORTH VIETNAM|NVN).*",r"ACTION AND DEBATE, .*",r"July-October 1964",r"IV\.C\.",r"1962-1964",r"IV\. B\. 4\. PHASED WITHDRAWAL OF U\.S\. FORCES.*"]
CFG={"IV-C-1":dict(drop=r("13"),titles=T),"IV-B-4":dict(drop=r("20"),titles=T,chron=r("13-18")),"IV-C-2a":dict(drop=r("8-12"),titles=T),"IV-C-2b":dict(drop=r("11-12"),titles=T),"IV-C-2c":dict(titles=T),
"IV-C-5":dict(drop=r("39-46"),titles=T,year=1965),"IV-C-6-a":dict(drop=r("23-24"),titles=T),"IV-B-3":dict(drop=r("40-42"),titles=T),"IV-C-6-b":dict(drop=r("6-7"),titles=T),"IV-C-6-c":dict(drop=r("5"),titles=T)}
C=CFG
C["IV-C-1"].update(name="4.C.1",title="U.S. Programs in South Vietnam, November 1963 - April 1965")
C["IV-B-4"].update(name="4.B.4",head={(13,"PHASED WITHDRAWAL OF U.S. FORCES: 1962-1964"):"CHRONOLOGY"})
C["IV-C-2a"].update(name="4.C.2.a")
C["IV-C-2b"].update(name="4.C.2.b",head={(67,"DRAFT RESOLUTION ON SOUTHEAST ASIA"):"Tab A. Draft Resolution on Southeast Asia",(92,"SOUTHEAST ASIA RESOLUTION{1}"):"Tab C. Southeast Asia Resolution{1}"})
C["IV-C-2c"].update(name="4.C.2.c",drop=r("24-25"),titles=T+[r"### October 1964 - January 1965",r"NOVEMBER 1964 - JANUARY 1965"])
C["IV-C-5"].update(name="4.C.5",level={(6,"I. Evolution of the Situation"):3,(8,"II. Themes Germane to the Strategy Debate"):3,(9,"III. Strategies for Ground Force Employment"):3,(9,"A. Strategy of Security"):4,(9,"B. Enclave Strategy"):4,(11,"C. Search and Destroy Strategy"):4,(12,"IV. Caveats"):3,(13,"V. Issues"):3})
C["IV-C-6-a"].update(name="4.C.6.a",level={(117,"APPENDIX"):4,(135,"I. MILITARY STRATEGY IN VIETNAM"):4,(142,"II. CONSOLIDATION AND EXTENSION OF GVN CONTROL"):4})
C["IV-B-3"].update(name="4.B.3",head={(45,"PART ONE ADVISORY STABILITY, 1954-1960"):"Part One. Advisory Stability, 1954-1960"},sub=(45,155))
C["IV-C-6-b"].update(name="4.C.6.b",first="## IV. Program 5",titles=T+[r"IV\. PROGRAM 5"])
C["IV-C-6-c"].update(name="4.C.6.c",first="## V. Program 6",titles=T+[r"V\. PROGRAM 6"])
# --- after the read-through and the look at the pictures (step e); own = my own decision, post = put right on the page after everything else
C["IV-C-1"].update(own={(28,1):"NSAM 328 | NSAM 328 promulgates the decisions of the 1 April meeting.",(102,1):"drop six-man teams in each of [the] authorized areas in North Vietnam",(128,1):None,(128,2):None},
 post=[(128,"322,187, 212,246 and 109,941.","212,246 and 109,941, which together make the new total of 322,187.")])
C["IV-B-4"].update(own={(14,1):"365 M (SecDef goal). MAP for FY 1964 had been set",(27,1):None,(30,1):None},post=[(27,"[[NOTE: Excludes PCHT.]]\n\n",""),(30,"(thousands)\n\n","")])
C["IV-C-2a"].update(own={},post=[(29,"The JCS said Hanoi's \"military capability","The JCS said [a reduction in] Hanoi's \"military capability")])
C["IV-C-2b"].update(own={(86,1):"[Note: To convert local Tonkin Gulf time to e.d.t., subtract 12 hours.]"},post=[(55,"<<It is apparent from this","¤It is apparent from this"),(86,"Tonkin Gulf time,{1} the","Tonkin Gulf time, the"),(90,"I believe I mentally deducted>>","I believe I mentally deducted--\n\n[Here the study's copy of the hearing breaks off.]"),
 (74,"> In any event, the interest of the Committee","[Of this letter from Senator Fulbright to the Secretary of Defense the study's copy has only the last page.]\n\n> In any event, the interest of the Committee")])
C["IV-C-2c"].update(own={(41,1):"Lending [weight] to this judgment were admissions that"},post=[])
C["IV-C-5"].update(own={(18,1):"37,000 Regular Forces; 100,000 ± Irregulars and Militia. Confirmed strength up 33",(18,2):"5 Regimental Hq, 50 Battalions, 145 Separate Companies, 35 Separate Platoons",(28,1):"coastal enclaves. Phase II - Operations from the",(29,1):"Chu Lai. Airmobile Division - Qui Nhon, Nha Trang. ROK Division - Quang"})
C["IV-C-6-a"].update(own={(142,1):None})
C["IV-B-3"].update(own={(16,1):""})
C["IV-C-6-b"].update(own={})
C["IV-C-6-c"].update(own={})
import re as _re
def _c5(P):
    """IV.C.5: the two cables bound in as whole pages go where the text calls for them, their transmission heads become one line"""
    a,b=P[80].split("\n\nThus was the Ambassador propelled",1); P[80]=a; P[85.5]="Thus was the Ambassador propelled"+b
    P[81]="> Embassy Saigon 3423 to the Secretary of State, April 17, 1965.\n\n"+P[81][P[81].index("> THIS MESSAGE UNDERTAKES"):]; P[84]=P[84][P[84].index("> QUOTE THE JCS"):]
    i=P[106].index("> 1. THERE HAS BEEN"); P[106]="> COMUSMACV 20055 to CINCPAC, information JCS, 131515Z June 1965. Subject: Concept of operations -- force requirements and deployments, SVN. References: MACV 070335Z and CINCPAC 112210Z.\n\n"+P[106][i:]
    P[101]="> [Items 1 and 2 of sub-paragraph 'A' are missing in the study.]\n\n"+P[101]
    k=P[16].index("US/FW: U.S. and Free World"); P[16]=P[16][:k].rstrip().replace("## CHRONOLOGY OF BUILD-UP ACTIVITY\n\n","## CHRONOLOGY OF BUILD-UP ACTIVITY\n\n[In this chronology US/FW stands for U.S. and Free World maneuver battalions in SVN, MAF for Marine Amphibious Force, MEB for Marine Expeditionary Brigade, MEF for Marine Expeditionary Force, BLT for Battalion Landing Team, and SLF for Special Landing Force.]\n\n")
    P[27]=P[27].replace(" | 173d & MEB appr. 30 Apr>>"," >>").replace(" | 173d & MEB appr. 30 Apr >>"," >>"); P[28]=P[28].replace("the remainder of an ROK division to Quang Ngai.","the remainder of an ROK division to Quang Ngai. | 173d & MEB appr. 30 Apr",1)
    return dict(sorted(P.items()))
C["IV-C-5"]["pre"]=_c5
_c5a=C["IV-C-5"]["pre"]
def _c5b(P): P=_c5a(P); P[109]=P[109][P[109].index("<<DRV FORCES"):]; P[112]=P[112][P[112].index("<<OPERATING"):]; return P
C["IV-C-5"].update(pre=_c5b,titles=T+[r"PHASE I IN THE BUILD-UP OF U\. ?S\. FORCES.*"])
C["IV-B-3"].update(titles=T+[r"IV\. ?B\. ?3\. THE ADVISORY BUILD-UP, 1961-67",r"28 May 1967"])
C["IV-C-2b"]["post"]+=[(19,"designed to [verb missing, e.g. destroy] both","designed to [destroy] both")] if False else []
def _b6(P):
    for p in (101,102): P[p]=_re.sub(r" ?\(\[\[\?\d+\]\]\)","",P[p])
    return P
C["IV-C-6-b"]["pre"]=_b6
C["IV-B-5"]=dict(name="4.B.5",titles=T+[r"THE OVERTHROW OF NGO DINH DIEM,?",r"THE OVERTHROW OF NGO DINH DIEM,? MAY ?- ?NOVEMBER,? 1963",r"MAY ?- ?NOVEMBER,? 1963"],chron=[])
C["IV-B-5"].update(endnotes=True,head={(42,"I INTRODUCTION"):"I. INTRODUCTION"},e=False)

# --- last places, 24 December
C["IV-C-1"]["post"]+=[(128,"up from 207,41? (last digit missing, cannot be told from the page)?; (one digit missing, not recoverable from the page) 92,265","up from about 207,400 [the last digit is missing on the page]; 92,265")]
C["IV-C-5"]["post"]=C["IV-C-5"].get("post",[])+[("*","4. CONCEPT OF EMPLOYMENT.","4. Concept of employment."),("*","paral- lel","parallel")]
C["IV-C-6-a"]["post"]=C["IV-C-6-a"].get("post",[])+[("*","POPULATION AND HAMLET CONTROL\n\n",""),("*","Southeast Asia Deployment Program #4-summary schedule\n\n(To be used for Manpower and Logistical Planning and Financial Budgeting)\n\n",""),("*","\n\nProgram #4\n\nOASD/SA/SEA Programs Division\n\nNovember 17, 1966","")]
C["IV-B-3"]["post"]=C["IV-B-3"].get("post",[])+[("*","1/ Data on Assigned manpower not available prior to June 1962\n\n2/ Includes 350 men in TERM\n\nSource:","[Note: Data on assigned manpower are not available before June 1962. One figure includes 350 men in TERM.]\n\nSource:")]
C["IV-C-6-b"]["post"]=C["IV-C-6-b"].get("post",[])+[("*","Dan Chi [[?231]]/A/SD","Dan Chi 231/A/SD")]
C["IV-B-5"].pop("e",None)
C["IV-B-5"]["post"]=C["IV-B-5"].get("post",[])+[("*","\n\n1 Nov 1963\n\n","\n\n1 Nov 1963.\n\n"),("*","\n\n2 Nov 1963\n\n","\n\n2 Nov 1963.\n\n"),("*","IV. B. 5. THE OVERTHROW OF NGO DINH DIEM MAY-NOVEMBER 1963\n\n","")]
C["IV-C-6-b"]["post"]+=[("*","COMUSMACV's Minimum Force Requirement - An Analysis\n\n","#### COMUSMACV's Minimum Force Requirement: An Analysis\n\n"),("*","### Part II\n\n### Analysis of Opposing Courses of Action\n\n","#### Part II. Analysis of Opposing Courses of Action\n\n"),
 ("*","a/ Includes one Armored Cavalry","[Note: a. Includes one Armored Cavalry"),("*","from Okin.\n\nb/ 6 bns of 101st Abn plus 1 airborne tank bn\n\nc/ Trained personnel not available under current rotation policy\n\nd/ Further analysis may show more available\n\ne/ Using","from Okinawa. b. 6 battalions of 101st Airborne plus 1 airborne tank battalion. c. Trained personnel not available under current rotation policy. d. Further analysis may show more available. e. Using")]
C["IV-B-3"]["post"]+=[("*","\n\n[Note: May 1968.]",""),("*","## Part Two\n\n## The Advisory Build-Up, 1961-1967","## Part Two. The Advisory Build-Up, 1961-1967"),("*","#### Marine Combined Action Platoons (Caps)","#### Marine Combined Action Platoons (CAPs)"),("*","#### Taors, Senior Advisors","#### TAORs, Senior Advisors"),
 ("*","#### MACV'S Gradualistic","#### MACV's Gradualistic"),("*","#### MACV'S Preferred","#### MACV's Preferred"),("*","#### MACV'S Preference","#### MACV's Preference"),("*","#### RVNAF'S Role","#### RVNAF's Role"),
 ("*","#### 4. Administrative and Logistics Support\n","4. Administrative and logistics support.\n"),("*","#### 4. (C) Provincial Forces:\n\n#### a. Regional Forces (RF)\n","4. Provincial Forces: a. Regional Forces (RF).\n"),("*","#### b. Popular Forces (PF)\n","b. Popular Forces (PF).\n"),("*","\"2. (C) ARVN REGULAR FORCES:","\"2. ARVN Regular Forces:"),("*","\n3. (C) US/FWMAF.\n","\n3. US/FWMAF.\n")]
C["IV-C-6-a"]["post"]+=[("*","not so much tto do more","not so much to do more")]
C["IV-C-2b"]["post"]+=[("*","25 May 1964\n\n## Tab A. Draft Resolution on Southeast Asia\n","## Tab A. Draft Resolution on Southeast Asia, 25 May 1964\n"),("*","[Of this letter from Senator Fulbright","## Tab B. [Hearing of the Senate Foreign Relations Committee on the Tonkin Gulf Incidents, February 20, 1968]\n\n[Of this letter from Senator Fulbright"),("*","\n\n1/ Text of Public Law 88-408","\n\n[Note: Text of Public Law 88-408"),("*","approved Aug. 10, 1964.","approved Aug. 10, 1964.]")]
C["IV-C-6-b"]["post"]+=[("*","from war reserve.\n\nf/ Five","from war reserve. f. Five"),("*","SEA lift would result.\n\ng/ To","SEA lift would result. g. To"),("*","operations after 1969.\n\nh/ Destroyer","operations after 1969. h. Destroyer"),("*","reactivated Mothballed DDs.\n\ni/ Includes","reactivated Mothballed DDs. i. Includes"),("*","returned to CONUS to augment the training base.","returned to CONUS to augment the training base.]")]
_b6a=C["IV-C-6-b"]["pre"]
def _b6b(P):
    P=_b6a(P)
    for p in (27,61): P[p]="## FOOTNOTES\n\n"+P[p]              # the lists of chapters A and B have no heading on the page
    return P
C["IV-C-6-b"]["pre"]=_b6b
C["IV-C-6-b"]["post"]+=[("*","\n\n1/ These gross estimates of costs include one time costs; such as equipping a division, reactivation BB, etc, and annual recurring costs such as pay, O&M, etc. For details see Annex A.","\n\n[Note: These gross estimates of costs include one-time costs, such as equipping a division or reactivating a battleship, and annual recurring costs such as pay.]"),
 ("*","\n\na/ Includes the 198th Brigade (3 Infantry battalions)\n\nb/ Includes the 101 Div (-), 11th Brigade and 3 separate battalions (13 infantry battalions)\n\nc/ Includes 9th MAB, currently authorized in SVN until 1 Sept. (3 infantry battalions)\n\nd/ Less Service portion of civilianization to be determined.\n\ne/ OSD estimate of Service breakout of civilianization. Actual breakdown is undetermined.","")]
C["IV-B-3"]["post"]+=[("*","the the announcements","the announcements"),("*","hamlets rated A=5,B=4,C=3,D=2,E=1,VC=0","hamlets rated A counting 5, B 4, C 3, D 2, E 1 and VC 0"),("*","hamlets- includes abandoned,planned","hamlets include abandoned and planned ones")]
C["IV-C-5"]["post"]+=[("*","a victory. The The initiative","a victory. The initiative"),("*","upon the population- that is","upon the population -- that is"),("*","VC/ DRV","VC/DRV"),("*","100,000 ± Irregulars","100,000 (plus or minus) Irregulars")]
C["IV-C-2c"]["post"]+=[("*","in Laos was was \"the right","in Laos was \"the right")]
C["IV-C-6-a"]["post"]+=[("*","> : WEAKNESSES OF THE GVN","> Weaknesses of the GVN."),("*","[Note: a/ 1.5 times","[Note: 1.5 times"),("*","[Note: b/ 2 times","[Note: 2 times"),("*","> A) THE MOST OBVIOUS IS BY DEFEAT IN BATTLE.","> A) The most obvious is by defeat in battle.")]
C["IV-B-4"]["post"]=C["IV-B-4"].get("post",[])+[("*","\n\n[Note: Msg State 476 to Saigon, 24 Sep 63, TOP SECRET EYES ONLY for AMBASSADOR LODGE and SECRETARY McNAMARA; MSG Saigon 593 to State, 24 Sep 63, TOP SECRET EYES ONLY for PRESIDENT FROM McNAMARA.]",""),("*","\n\n[Note: Ltr CJCS (Taylor) to President Diem of RVN, 1 Oct 63 (delivered 2 Oct 63), TOP SECRET.]","")]
C["IV-C-5"]["post"]+=[("*","[offen]sive","offensive")]
