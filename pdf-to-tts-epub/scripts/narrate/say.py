"""say.py -- turns printed text into the words a narrator would say.

say(text) returns text ready for the misaki phonemizer: years, dates, money, percentages, ranges, fractions, degrees, times, cable
numbers and aircraft names spelled out; acronyms read as letters or as words; slashes, dashes, brackets and quotation marks
turned into pauses; all-capital lines read as ordinary ones; difficult names given exact sounds. plain(text) removes the sound
markup again. Written for the Pentagon Papers (Vietnam War names and military usage); everyday.py holds what other books need, and about(text)
finds out which of the two a book is.

For another project put a say_project.py in the working directory with any of:
  LETTERS = "NRC FAA"                       acronyms read letter by letter
  SOUNDS  = {"Goethe": "ɡˈɜɹtə"}            exact sounds, in misaki's phonemes (US English)
  WORDS   = [(r"Bn\\.", "Battalion")]        regular expression -> words
  FIRST   = [("printed", "said")]           plain swaps made before anything else
  BREATHS = ["last words|next words"]       a comma for the voice alone, where a speaker would breathe
  CABLE   = True                            telegrams in shorthand ("Dept believes Govt wld ..."): see cablese.py
  VIETNAM = True or False                   use the Vietnamese sounds or not; left out, about() decides by the text
"""
import re
from num2words import num2words as nw
re._MAXCACHE=re._MAXCACHE2=8192                        # Python keeps only 512 compiled rules; there are more here, and compiling them anew for every paragraph took ten times as long
MON="January|February|March|April|May|June|July|August|September|October|November|December|Feb\\."
def card(n): return nw(int(n)).replace(","," ").replace(" and "," ").replace("  "," ")
def year(n):
    n=int(n); a,b=divmod(n,100)
    if b==0: return card(a)+" hundred"
    return card(a)+(" oh " if b<10 else " ")+card(b)
L=dict(A="ˈA",B="bˈi",C="sˈi",D="dˈi",E="ˈi",F="ˈɛf",G="ʤˈi",H="ˈAʧ",I="ˈI",J="ʤˈA",K="kˈA",L="ˈɛl",M="ˈɛm",N="ˈɛn",O="ˈO",P="pˈi",Q="kjˈu",R="ˈɑɹ",S="ˈɛs",T="tˈi",U="jˈu",V="vˈi",W="dˈʌbəljˌu",X="ˈɛks",Y="wˈI",Z="zˈi")
L["&"]=" ənd "
def letters(w): return "".join(L[c].replace("ˈ","ˌ") for c in w[:-1])+L[w[-1]]
WORDS=[(r"MIGs","migs"),(r"MiGs","migs"),(r"MiG","mig"),(r"SEADRAGON","Sea Dragon"),(r"SEA CABIN","Sea Cabin"),(r"SVNamese","South Vietnamese"),(r"VIET NAM","Vietnam"),(r"Viet Nam","Vietnam"),(r"Viet-Namese","Vietnamese"),(r"Viet-Nam","Vietnam"),(r"NE RR","northeast railroad"),(r"RR","railroad"),(r"MR\.","Mr."),(r"DR\.","Dr."),(r"OK","okay"),(r"J\.C\.S\.","JCS"),(r"N\.J\.","New Jersey"),(r"Va\.","Virginia"),(r"Ft\.","Fort"),(r"vs\.","versus"),(r"et al\.(?!\s+[A-Z][a-z]+ [a-z])","et al"),(r"MM\.(?= [A-Z])","Messieurs"),(r"WALLEYE","Walleye"),(r"KOMAR","Komar"),(r"TALOS","Talos"),(r"YAK","Yak"),(r"TAB","Tab"),(r"PWs","PW's"),(r"Westy's","Westy's"),(r"SEA DRAGON","Sea Dragon"),(r"SEA",lambda m:"Southeast Asia" if VIETNAM else "sea"),(r"JASON","Jason"),(r"TASS","Tass"),(r"NIKE","Nike"),(r"SADEYES","SADEYE's"),(r"FY","fiscal year"),(r"Lt\. General","Lieutenant General"),(r"Lt\. Gen\.","Lieutenant General"),(r"Maj\. Gen\.","Major General"),(r"Brig\. Gen\.","Brigadier General"),(r"(?<!Maj\. )(?<!Brig\. )Gen\.","General"),(r"Adm\.","Admiral"),(r"Sen\.","Senator"),(r"Sec\.","Secretary"),(r"Gov\.","Governor"),(r"Asst\.","Assistant"),(r"Sgd","signed"),(r"NVNese","North Vietnamese"),(r"SVNese","South Vietnamese"),(r"VNese","Vietnamese"),(r"NVN","North Vietnam"),(r"SVN","South Vietnam"),(r"VN","Vietnam"),(r"SEAsia","Southeast Asia"),
 (r"(?i:rpt)\.?","repeat"),(r"(?i:unqte)","unquote"),(r"(?i:qte)","quote"),(r"Lt\.? Gen(?= [A-Z])","Lieutenant General"),(r"Maj\.? Gen(?= [A-Z])","Major General"),(r"Brig\.? Gen(?= [A-Z])","Brigadier General"),(r"Gen(?= [A-Z])","General"),(r"Adm(?= [A-Z])","Admiral"),(r"Capt(?= [A-Z])","Captain"),(r"Maj(?= [A-Z])","Major"),(r"ASAP","as soon as possible"),(r"NW(?= (?:of|corner|part))","northwest"),(r"SW(?= (?:of|corner|part))","southwest"),(r"NE(?= (?:of|corner|part))","northeast"),(r"SE(?= (?:of|corner|part))","southeast"),(r"SecArmy","Secretary of the Army"),(r"Rte\.?","Route"),(r"[Gg]ov't","government"),(r"FonOff","Foreign Office"),(r"Fon ?[Mm]in","Foreign Minister"),(r"Sovs","Soviets"),(r"Sov","Soviet"),(r"Secy","Secretary"),(r"Ref(?=:)","Reference"),(r"[Rr]eftel","reference telegram"),
 (r"AFL-CIO","AFL, CIO"),(r"Msg\.?","message"),(r"[Mm]sgs","messages"),(r"Ass't","Assistant"),(r"Amb\.?","Ambassador"),(r"CG(?=,? (?:\d|(?:[a-z]+-)?(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|[a-z]+teenth|[a-z]+tieth)\b|First|Second|Third|Fourth|One\b|Two\b|Three\b|I{1,3}\b))","Commanding General"),(r"Emb[Oo]ff","Embassy officer"),(r"Con[Gg]en","Consul General"),(r"SE Asia","Southeast Asia"),(r"Tues","Tuesday"),(r"Thurs","Thursday"),
 (r"CY","calendar year"),(r"PM","Prime Minister"),(r"World War II","World War Two"),(r"MIG","mig"),(r"World War III","World War Three"),(r"Region IV","Region Four"),(r"ROLLING THUNDER","Rolling Thunder"),(r"OPTION","Option"),(r"BUT","But"),(r"Pres\.","President"),(r"Cdns","Canadians"),(r"Cdn","Canadian"),(r"govts\.?","governments"),(r"Govts\.?","Governments"),(r"Govt\.?","Government"),(r"govt\.?","government"),(r"Lt\.?(?= (?:Colonel|General|Commander)\b)","Lieutenant"),(r"LTC","Lieutenant Colonel"),(r"Mme\.?","Madame"),(r"Corp\.","Corporation"),(r"AmEmbassy","American Embassy"),(r"Lt\.? Col\.?","Lieutenant Colonel"),(r"Maj\.? Gen\.?","Major General"),(r"Brig\.? Gen\.?","Brigadier General"),(r"Capt\.","Captain"),(r"Maj\.","Major"),(r"Lt\.","Lieutenant"),(r"Bns\.?","Battalions"),(r"Bn\.?","Battalion"),(r"Inf\.?","Infantry"),(r"Divs\.?","Divisions"),(r"Div\.?","Division"),(r"Regts\.?","Regiments"),(r"Regt\.?","Regiment"),(r"Bdes\.?","Brigades"),(r"Bde\.?","Brigade"),(r"Abn\.?","Airborne"),(r"Cav\.?","Cavalry"),(r"Arty\.?","Artillery"),(r"Engr\.?","Engineer"),(r"Sqdn\.?","Squadron"),(r"(?:Hqs|HQs|HQ|Hq|Hdqrs|hqs|hq)\.?","headquarters"),(r"C[Ii][Nn]C","Commander in Chief"),(r"P\.L\.","Public Law"),(r"Inc\.","Incorporated"),(r"Encls?\.?(?= (?:[A-Z\d@]|(?:one|two|three|four|five|six|seven|eight|nine|ten)\b))","Enclosure"),(r"App\.?(?= (?:\d|@|[IVX]+\b|(?:one|two|three|four|five|six|seven|eight|nine|ten)\b))","Appendix"),(r"et al\.(?!\s+[A-Z][a-z]+ [a-z])","et al"),(r"Rep","Representative"),(r"Col\.","Colonel"),(r"Amb\.","Ambassador"),(r"mos\.?",lambda m:"months" if CABLE or m[0].endswith(".") or re.search(r"(?:\d|\b(?:"+NUM1+r"|few|several|next|last|past|coming|of)) $",m.string[:m.start()]) else m[0]),(r"ans\. qn\.","answer question"),(r"Viet-Nam","Vietnam")]
ACR="HMM GOA USASGV ORE VNA NCNA AFP UPI LBJ USIB POL JCSM JCS DRV GVN VC NLF NVA PAVN LOC USSR SNIE DIA CIA INR OSD RSM ECM CJCS NSA NMCC ICC GRC UN UK US RD NE RT AR DPM DMZ DOD DDR&E R&D MIT IDA TFS RVN CPR CVA CBU BLU USIA ARVN_ ICBM ABM CVN ASD DASD ISA PP EA PR GNP CTZ SOP TV WBLC JTM WTOP PW TS ABC NBC CBS USAF USMC USN USA FBI NSC UNSC NM_ AP UPI DC TS_ ROK IG RLT BLT USG GOC GOI GOJ GMT EST EDT XYZ FYI DCM ICRC KGB UAR USUN FBIS BBC POW CPSU NFLSV AFL CIO EDC ECA VPA MDAP SMM MSU OCB CNO ICA TOE NCO GDR TVA VWP GOP OAS OSS OWI SOE CBI FFI DRVN CBC CAS JIC VNQDD MDA FEC SDC MOD TDY RCT CIP CTO UNGA UNR SSE BOB BAR FOA MSA MSP OSP ODM AEC GHQ NCO USIS GOB AID JGS CIDG PL RF PF TAOR RLG KIA ERP USS FSO AFC RLAF PRC SVN NVN NRM FAO JCRR DTG USARV VNMC JTD USAID MRC BOQ SLF MSTS IAC NLFSV UNO PCI ICP DMH DGER CCAF RKG DJSM OSO BSN PEO OCO OSA VNN SEACDT HES RFE RRU VOA VNSF GCI OASD MRP FLN MEB BLT NVN KMT CCP FDR VML RLA MND MNR RGK NLD IMF SWNCC IBRD MCM".replace(" ARVN_","").replace(" NM_","").replace(" TS_","").split()
PH={"Ho Chi Minh":"hˈO ʧˌi mˈɪn","Tet":"tˈɛt","Hanoi":"hænˈY","Haiphong":"hˌIfˈɔŋ","CINCPAC":"sˈɪŋkpˌæk","COMUSMACV":"kˌɑmjˌuˌɛsmˈækvˌi","SEATO":"sˈitO","NATO":"nˈATO","AAA":"tɹˌɪpᵊlˈA","NSAM":"ˈɛnsˌæm","NODIS":"nˈOdˌɪs","EMBTEL":"ˈɛmtˌɛl","SAC":"sˈæk","SAM":"sˈæm","SpeCat":"spˈɛkˌæt","SecDef":"sˈɛkdˌɛf",
 "Phuc Yen":"fˈʊk jˈɛn","Uong Bi":"ˌuˈɔŋ bˈi","Hon Gai":"hˈɔn ɡˈI","Thai Nguyen":"tˈI nwˈɪn","Cam Pha":"kˈɑm fˈɑ","Chan-chiang":"ʧˌɑnʤˈɑŋ","Chanchiang":"ʧˌɑnʤˈɑŋ","Bassac":"bəsˈæk","Tri Quang":"tɹˈi kwˈɑŋ","Hue":"hwˈA",
 "Nguyen Chanh Thi":"wˈɪn ʧˈɑn tˈi","Thi":"tˈi","Ky":"kˈi","Khanh":"kˈɑn","Kosygin":"kəsˈiɡɪn","DeGaulle":"dəɡˈɔl","Danang":"dənˈæŋ","DaNang":"dənˈæŋ","Radhakrishnan":"ɹˌɑdəkɹˈɪʃnən","Nkrumah":"ənkɹˈumə","Krag":"kɹˈɑɡ","Luns":"lˈʊns","Sainteny":"sˌæntənˈi",
 "Campha":"kˈɑm fˈɑ","Le Duan":"lˌA zwˈɑn","Ia Drang":"ˈiə dɹˈæŋ","wrongheadedness":"ɹˌɔŋhˈɛdᵻdnəs","powerplants":"pˈWəɹplˌænts","Geyelin":"ɡˈAlɪn","Pham Van Dong":"fˈɑm vˈɑn dˈɔŋ","U Thant":"ˈu θˈɑnt","Rostow":"ɹˈɔstˌW","Unger":"ˈʌŋəɹ","Kra":"kɹˈɑ","Komer":"kˈOməɹ","Deutch":"dˈYʧ","Chieu":"ʧˈu","couched":"kˈWʧt","MAAG":"mˈæɡ","ANZUS":"ˈænzəs","materiel":"mətˌɪɹiˈɛl","recce":"ɹˈɛki","Yalu":"jˈɑlu",
 "B-O":"bˌiˈO","B-P":"bˌipˈi","JcS":letters("JCS"),"PoL":letters("POL"),"McNamara":"mˈæknəmˌɛɹə","McNaughton":"məknˈɔtᵊn","McGeorge":"məkʤˈɔɹʤ",
 "USCINCPAC":"jˌuˌɛs sˈɪŋkpˌæk","PACAF":"pˈækˌæf","PACFLT":"pˈækflˌit","CINCPACAF":"sˈɪŋkpˌækˌæf","MACV":"mˈækvˌi","CINCSAC":"sˈɪŋksˌæk","SADEYE":"sˈædˌI","ARVN":"ˈɑɹvɪn","SEACABIN":"sˈikˌæbɪn","SEACABIN's":"sˈikˌæbɪnz","SECDEF":"sˈɛkdˌɛf","SECSTATE":"sˈɛkstˌAt","AMEMBASSY":"əmˈɛɹɪkən ˈɛmbəsi","DEPTEL":"dˈɛptˌɛl","NIE":"ˌɛnˌIˈi",
 "Kistiakowsky":"kˌɪstiəkˈɔfski","Wiesner":"wˈiznəɹ","Jerrold":"ʤˈɛɹəld","Zacharias":"zˌækəɹˈIəs","Katzenbach":"kˈætsənbˌɑk","Picatinny":"pˌɪkətˈɪni","bona fides":"bˌOnə fˈIdiz","per se":"pˌɜɹ sˈA","communique":"kəmjˌunəkˈA","queried":"kwˈɪɹid","Tass":"tˈæs","Nike":"nˈIki",
 "Thakhek":"tɑkˈɛk","Tchepone":"ʧəpˈOn","Pathet":"pˈɑθət","Muong Sen":"mˈuɔŋ sˈɛn","Mu Gia":"mˈu ʒˈɑ","Ha Gia":"hˈɑ ʒˈɑ","Gia Lam":"ʒˈɑ lˈɑm","Can Thon":"kˈɑn tˈɔn","Kep":"kˈɛp","Xom Trung Hoa":"sˈɔm ʧˈʊŋ hwˈɑ","Yen Vien":"jˈɛn vjˈɛn","Van Dien":"vˈɑn djˈɛn","Nam Dinh":"nˈɑm dˈɪn","Cam Ranh":"kˈæm ɹˈæn","Thieu":"tjˈu","Khe Sanh":"kˌA sˈɑn","Dien Bien Phu":"djˌɛn bjˌɛn fˈu","Dienbienphu":"djˌɛn bjˌɛn fˈu","Phnom Penh":"pənˌɔm pˈɛn","Nhan Dan":"nˈɑn zˈɑn",
 "Nitze":"nˈɪtsə","Warnke":"wˈɔɹnki","Goulding":"ɡˈuldɪŋ","Souvanna Phouma":"suvˈɑnə fˈumə","Souvanna":"suvˈɑnə","Phouma":"fˈumə","Sihanouk":"sˈiənˌuk","Ngo Dinh Diem":"nˈO dˈɪn ziˈɛm","Diem":"ziˈɛm","Nguyen":"wˈɪn","Marcovich":"mˈɑɹkəvˌɪʧ","Aubrac":"Obɹˈɑk","Dobrynin":"dəbɹˈinɪn","Podgorny":"pɑdɡˈɔɹni",
 "Quang Tri":"kwˈɑŋ tɹˈi","Quang Ngai":"kwˈɑŋ nˈI","Quang Binh":"kwˈɑŋ bˈɪn","Dak To":"dˈɑk tˈO","Con Thien":"kˈɑn tiˈɛn","Loc Ninh":"lˈɑk nˈɪn","Hoa Lac":"hwˈɑ lˈɑk","Kien An":"kiˈɛn ˈɑn","Cat Bi":"kˈæt bˈi","Lang Son":"lˈæŋ sˈɔn","Thanh Hoa":"tˈɑn hwˈɑ","Viet Tri":"viˈɛt tɹˈi","Bac Giang":"bˈɑk ʒˈɑŋ","Hai Duong":"hˈI dwˈɔŋ","Doumer":"dumˈɛɹ","Ginsburgh":"ɡˈɪnzbɜɹɡ","Habib":"həbˈib","DePuy":"dəpjˈu","U-Tapao":"ˈu təpˈW","U Tapao":"ˈu təpˈW","Chicom":"ʧˈIkˌɑm","Chicoms":"ʧˈIkˌɑmz","ChiCom":"ʧˈIkˌɑm","ChiComs":"ʧˈIkˌɑmz","CHINCOMs":"ʧˈɪnkˌɑmz","CINCPACFLT":"sˈɪŋkpˌækflˌit","FWMAF":"ˌɛfdˌʌbəljˌumˈæf","RVNAF":"ˌɑɹvˌiˈɛnæf","CORDS":"kˈɔɹdz","Chargé":"ʃɑɹʒˈA","Hué":"hwˈA","Fresca":"fɹˈɛskə","Lippmann":"lˈɪpmən","Loory":"lˈʊɹi","Fanfani":"fɑnfˈɑni","Halperin":"hˈælpəɹɪn","Steadman":"stˈɛdmən","Ridgway":"ɹˈɪʤwˌA","Acheson":"ˈæʧəsən","Burchett":"bˈɜɹʧət","Komar":"kˈOmˌɑɹ","Talos":"tˈAlˌɑs","Bac Mai":"bˈɑk mˈI","Nam Phong":"nˈɑm fˈɔŋ","Gio Linh":"ʤˈO lˈɪn","Trinh":"tɹˈɪn","toto":"tˈOtO","sequitur":"sˈɛkwɪtəɹ","WALLEYE":"wˈɔlˌI","Averell":"ˈAvəɹəl","Thailand":"tˈIlˌænd","Glassboro":"ɡlˈæsbˌɜɹO","Inchon":"ˈɪnʧˌɑn","Los Angeles":"lˌɔs ˈænʤələs","Stennis":"stˈɛnɪs","Enthoven":"ˈɛnthˌOvən","resow":"ɹisˈO","guerilla":"ɡəɹˈɪlə","guerillas":"ɡəɹˈɪləz","Symington":"sˈImɪŋtən","Byrd":"bˈɜɹd","renomination":"ɹˌinɑmənˈAʃən","redemilitarization":"ɹˌidimˌɪləTəɹəzˈAʃən","resolidify":"ɹˌisəlˈɪdəfˌI","retargeted":"ɹitˈɑɹɡəTᵻd","retargetting":"ɹitˈɑɹɡəTɪŋ","reconcentration":"ɹˌikɑnsəntɹˈAʃən","recuperability":"ɹəkˌupəɹəbˈɪləTi","regroupees":"ɹˌiɡɹupˈiz","Momyer":"mˈOmIəɹ","Sino":"sˈInO","Politburo":"pˈɑlɪtbjˌʊɹO","materiel's":"mətˌɪɹiˈɛlz"}
from cablese import expand, W as CW
from everyday import everyday
FIRST=[]; SLASH=" "; CABLE=False
try:
    from vietnam_names import SOUNDS as _s
    PH.update(_s)                                                                                                  # looked up and heard in 49 volumes: they win over the first guesses above
except ImportError: pass
try:
    from english_sounds import SOUNDS as _e, PHRASES as _f
    for _k,_v in {**_e,**_f}.items():
        for _w in {_k,_k[:1].upper()+_k[1:],"-".join(x[:1].upper()+x[1:] for x in _k.split("-"))," ".join(x[:1].upper()+x[1:] for x in _k.split(" "))}: PH.setdefault(_w,_v)
except ImportError: pass
try:
    import os as _os, sys as _sys
    if _os.path.exists("say_project.py"):
        _sys.path.insert(0,_os.getcwd()); import say_project as _p
        ACR+=getattr(_p,"LETTERS","").split(); PH.update(getattr(_p,"SOUNDS",{})); WORDS[:0]=getattr(_p,"WORDS",[]); FIRST+=getattr(_p,"FIRST",[]); SLASH=getattr(_p,"SLASH",SLASH); CABLE=getattr(_p,"CABLE",False)
except ImportError: pass
_own=set(getattr(globals().get("_p"),"SOUNDS",{}))                       # a sound given in say_project.py wins over the letters
for a in ACR:
    if a not in _own: PH[a]=letters(a)
def tree(words):                                                                                                   # one pattern for thousands of names, the longest name first
    T={}
    for w in words:
        d=T
        for c in w: d=d.setdefault(c,{})
        d[""]=1
    def f(d):
        A=[re.escape(c)+f(x) for c,x in sorted(d.items()) if c]
        if not A: return ""
        s=A[0] if len(A)==1 and "" not in d else "(?:"+"|".join(A)+")"
        return s+"?" if "" in d else s
    return f(T)
KEYS=re.compile(r"(?<![A-Za-z(/&])("+tree(PH)+r")('s|s|'ll|'d|'ve|'re)?(?![A-Za-z]|\]\(|'[a-z])")
VIETNAM=getattr(globals().get("_p"),"VIETNAM",None); STERLING=False                                                    # is this a book on Vietnam? does it count in shillings? about() looks
ELSEWHERE=set("""Badon Baria Blao Bonnet Boye Buyen Cao Castries Cham Chams Chi Chi's Co Cuc Cung Dao De Do's Doh Doh's Don Don's Duc Gua Hinh Hre Hue Hum Huu Jean Jeh Kep Kha Khoi Ky Lam Lange Lapin Le Leon Lucet
 Ly Mahon Mayer Meo Metis Millet Mobile Moi Mois Mus Nambo Nape Nasan Nes Nung Ole Ordre Petri Phat Pinay Quat Revers Ros Sang Seno Spera Sre Sung Suu Tach Tam Tan Tanh Thach Thang Thao Thi Thien Thinh Tho Thoi Thu Thuc
 Tien Tran Tri Truan Tuh Ty Ung Urah Vy HMM ORE TOE MOD BOB BAR GOB AID UNO CAT""".split())|{"General Don","General To","Colonel Chi","Colonel Dong","Colonel Lac","Minister Do","Minister Ton","Radio Mobile","Long An","That Son","Con Son","Ben Cat","Cat Bi","An Dan","Ban Net","Do Son"}
def about(text=None):
    """Looks once at the whole book. The names of a book on Vietnam have their own sounds ("Don" is no Donald there, "Hue" a town, "SEA" Southeast Asia): in any other book these words are left to the voice.
    A line VIETNAM = True or False in say_project.py decides it by hand. Without a text it looks at the .md files in the working directory. Returns True for a book on Vietnam."""
    global VIETNAM,STERLING
    if text is None:
        import glob; text="\n".join(open(f,encoding="utf-8").read() for f in glob.glob("*.md")+glob.glob("sections/*.md"))
    if not hasattr(globals().get("_p"),"VIETNAM"): VIETNAM=len(re.findall(r"\bViet|\bIndo-?[Cc]hin|\bSaigon|\bHanoi|\b(?:VC|GVN|DRV)\b",text))>max(2,len(text.split())/1000)      # 37 to 300 times in 10,000 words in the Pentagon Papers, 0 in twelve other books
    STERLING=not VIETNAM and ("£" in text or "shilling" in text); return VIETNAM
def link(m):
    if not VIETNAM and m[1] in ELSEWHERE: return m[0]
    if m[2]=="s" and m[1] not in ACR and m[1]!="SAM" and not (m[1].isupper() and len(m[1])>4): return m[0]
    p=PH[m[1]]; 
    if m[2] in ("s","'s"): p+="ᵻz" if p[-1] in "szʧʤʃ" else ("s" if p[-1] in "ptkfθ" else "z")
    elif m[2]: p+={"'ll":"ᵊl","'d":"ᵻd" if p[-1] in "td" else "d","'ve":"ᵊv","'re":"əɹ"}[m[2]]                      # "Holmes'll come"
    return f"[{m[0]}](/{p}/)"
SMALL={"OF","AND","THE","TO","IN","ON","BY","FOR","AT","OR","AS","IS","NOT","BUT","A","AN","WITH","FROM","THAT","THIS","WHICH","WERE","WAS","ARE","BE"}
SHORT=set("GO SO DO HE WE MY ME IT IF UP NO".split())
MN="January February March April May June July August September October November December".split()
def num(x): return card(x.replace(",",""))
def dec(a,b): return (num(a) if a and a!="0" else "zero")+" point "+" ".join(card(c) for c in b)
def amount(x): return dec(*x.split(".")) if "." in x else num(x)
def tail(n):
    n=str(n)
    if len(n)==3 and n[1:]!="00": return card(n[0])+(" oh "+card(n[2]) if n[1]=="0" else " "+card(n[1:]))
    if len(n)==4 and n[2:]!="00": return card(n[:2])+(" oh " if n[2]=="0" else " ")+card(n[2:])
    return card(n)
NOTADJ="of|in|to|and|or|for|from|a|an|the|this|that|these|those|per|on|at|as|is|was|were|are|be|had|has|have|would|will|should|could|may|might|which|who|if|by|with|not|more|less|out|over|under|its|their|his|our|while|when|where|but|than|since|until|during|through|after|before|because|beginning|starting|plus|also|now|then|so|each|worth|under"
MONEYNOUN="program|programme|fund|loan|grant|package|problem|project|budget|saving|credit|contract|deficit|increase|reduction|cut|ceiling|gap|figure|level|mark|appropriation|supplemental|investment|shortfall|surplus|commitment|agreement|debt|bond|bill|subsidy|pledge"
NUMW="(?:(?:a|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[a-z]+teen|[a-z]+ty(?:-[a-z]+)?|hundred|thousand|million|billion|trillion|point|\\d[\\d,]*) )+"
def money(t):                                                                                                      # "$50 million development fund" is a "fifty million dollar development fund", "a $6 million per year subsidy" too
    t=re.sub(rf"\bdollars(?= (?:(?!(?:{NOTADJ})\b)[A-Za-z][\w.-]* ){{0,2}}(?:{MONEYNOUN})s?\b)","dollar",t,flags=re.I)
    return re.sub(rf"\b([Aa]n? {NUMW})dollars(?= per (?:year|month|week|day) (?!(?:{NOTADJ})\b)[a-z])",r"\1dollar",t)
def unit(n):                                                                                                       # 325th three twenty-fifth, 304th three oh fourth, 101st hundred and first
    a,b=divmod(n,100)
    if n==101: return "hundred and first"
    return card(a)+" hundredth" if b==0 else card(a)+(" oh " if b<10 else " ")+nw(b,to="ordinal")
def cable(n):                                                                                                      # 315 three fifteen, 1143 eleven forty-three, 3100 thirty-one hundred, 12953 one two nine five three
    if n[0]=="0" and 2<len(n)<5: return "oh "+cable(n.lstrip("0") or "0")
    if len(n)>4: return " ".join(card(c) for c in n)
    return card(n[:2])+" hundred" if len(n)==4 and n[2:]=="00" and n[1]!="0" else tail(n)
def clock(h,m): return ("zero zero" if h=="00" else "oh "+card(h) if h[0]=="0" else card(h))+(" hundred" if m=="00" else " oh "+card(m) if m[0]=="0" else " "+card(m))       # 0930 oh nine thirty, 1609 sixteen oh nine
def roman(r):
    v=[{"I":1,"V":5,"X":10}[c] for c in r]; return sum(-a if i+1<len(v) and a<v[i+1] else a for i,a in enumerate(v))
ROM=r"(?:X{0,3}(?:IX|IV|V?I{1,3}|V)|X{1,3})"                                                                       # I to XXXIX
UNITS="people|persons|men|women|children|troops|soldiers|officers|advis[eo]rs|civilians|guerrillas|cadres|members|miles|kilometers|km|nautical|meters|yards|feet|inches|acres|hectares|tons|barrels|gallons|sorties|missions|flights|aircraft|planes|helicopters|bombs|rounds|weapons|rifles|trucks|boats|battalions|regiments|divisions|percent|per|days|hours|minutes|seconds|years|months|weeks|times|killed|wounded|casualties|dead|refugees|students|demonstrators|monks|hamlets|villages|Americans|Vietnamese|million|billion|thousand|hundred|dollars|piasters"
POST="Hong Kong|Moscow|Paris|Saigon|Vientiane|New Delhi|London|Rangoon|Ottawa|Warsaw|Rome|Tokyo|Bangkok|Phnom Penh|Djakarta|Geneva|Bonn|Cairo|Belgrade|Bucharest|Budapest|Prague|Algiers|Karachi|Rawalpindi|Kuala Lumpur|Singapore|Taipei|Manila|Canberra|Stockholm|Oslo|Seoul|Hue|Danang|Vienna|Brussels|USUN|State|EMBTELs?|Embtels?|EmbTels?|DEPTELs?|Deptels?|DepTels?|DEFTELs?|Deftels?|DefTels?|CINCPAC|MACV|COMUSMACV|JCS|CAP|CAS Washington|CAS|MAC|[Tt]el|[Tt]elegrams?|[Cc]ables?|[Aa]irgrams?|[Dd]espatch|DULTE|Dulte|TEDUL|Tedul|SECTO|Secto|TOSEC|Tosec|POLTO|Polto|TOPOL|Topol|[Cc]ircular|DEPCIRTEL|Depcirtel|[Cc]irctel|[Uu]rtels?|[Mm]ytels?|Legtels?|Contels?|Publication|[Pp]ress [Rr]eleases?|Public Law|P\\.L\\.|Executive Order|NSC Actions?|[Yy]our|[Oo]ur|[Mm]y|Documents?"
PLACES=set("Hong Kong|Moscow|Paris|Saigon|Vientiane|New Delhi|London|Rangoon|Ottawa|Warsaw|Rome|Tokyo|Bangkok|Phnom Penh|Djakarta|Geneva|Bonn|Cairo|Belgrade|Bucharest|Budapest|Prague|Algiers|Karachi|Rawalpindi|Kuala Lumpur|Singapore|Taipei|Manila|Canberra|Stockholm|Oslo|Seoul|Hue|Danang|Vienna|Brussels|USUN|State".split("|"))
def number(d,label):                                                                                               # "Telegram 1964" and "CAS 1445" sound like a year and an hour: figure by figure in a volume of telegrams
    return " ".join("zero" if c=="0" else card(c) for c in d) if CABLE and label not in PLACES and re.fullmatch(r"1\d\d\d|2[0-4][0-5]\d",d) and not d.endswith("00") else d if re.fullmatch("19[3-7]\\d",d) else cable(d)
def cables(t):
    t=re.sub(r"\b(Directives?|Circulars?|Regulations?|Bulletins?|Manuals?|FM|Publications?)( Nos?\.| Numbers?)? (\d{1,3})-(\d{1,3})\b(?!-|,\d)",lambda m:f"{m[1]}{NUMBERED.sub(lambda k:'Number'+k[1],m[2] or '')} {tail(m[3])}, {tail(m[4])}",t)
    t=re.sub(r"(?<![\w/])AN/([A-Z]{3})[-/ ]?(?=\d)",r"@A@ @N@ \1 ",t)                                                    # AN/PRC-41, a radio
    t=re.sub(rf"\b((?:{POST}) )?Message (?=\d{{3,6}}\b)",lambda m:(m[1] or "")+("message " if m[1] else "Message "),t)
    t=re.sub(r"\bDA IN (\d{5,6})\b",lambda m:"@D@ @A@ IN "+" ".join("zero" if c=="0" else card(c) for c in m[1]),t); t=re.sub(r"\bJCS (\d{4})-(\d\d)\b",lambda m:f"JCS {cable(m[1])}, {card(m[2])}",t)      # Army message DA IN 130977; JCS 4188-63
    # "Saigon 2212 and 2254", "State's 12345", "Rangoon 392-396": numbers of cables, not quantities; a year stays a year
    def f(m):
        if re.match(r"(?i)(?:your|our|my|hue|geneva)$",m[1]) and len(re.match(r"\d+",m[3])[0])<4 and not (CABLE and m[1].lower() in ("your","our","my")): return m[0]
        k=re.sub(r"\d+",lambda d:number(d[0],m[1]),m[3].replace("-"," to ").replace("/"," and "))
        return f"{m[1]}{m[2] or ''} {k}"+("," if re.match(r" (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d",m.string[m.end():]) else "")                # "Embtel 1116 Jun 22"
    t=re.sub(rf"\b((?:{POST}|[Mm]essages?|[Nn]otes?|[Dd]ocuments?|[Ss]erials?|[Mm]emorandum|[Dd]ecrees?|[Rr]esolutions?|[Oo]rders?|[Ll]etters?),?) (No\.|Nos\.|[Nn]umbers?) ?(\d{{3,6}})\b(?!,\d)",lambda m:f"{m[1]} {'numbers' if 's' in m[2] else 'number'} {cable(m[3])}",t)
    return re.sub(rf"\b({POST})('s)? (\d{{3,6}}(?:(?:, and |, | and | or |-|/)\d{{3,6}})*)\b(?!,\d|\.\d|:\d|-\d|/\d|%|\s*(?:{UNITS})\b)",f,t)
LEX=set(); COMMON=set()                                                                                             # COMMON: ordinary words, in small letters (names stand in the second list)
try:                                                                                                               # the voice's own dictionary tells a word in capitals ("NOT", "RUSK") from an acronym nobody has listed ("MDAP", "JCRR")
    import json as _j, os as _o, importlib.util as _u
    for _f in ("us_silver.json","us_gold.json"): _d=_j.load(open(_o.path.join(_o.path.dirname(_u.find_spec("misaki").origin),"data",_f),encoding="utf-8")); LEX|=set(_d)
    COMMON={w for w in _d if w.islower()}
except Exception: pass
_AC={}; _ENDS={}
def sayable(b):                                                                                                    # can it be a word at all? "DNA" and "LASL" begin or end as no English word does
    if not _ENDS:
        from collections import Counter
        w=[x.lower() for x in LEX if x.isalpha() and len(x)>2]; A=Counter(re.match("[^aeiouy]*",x)[0] for x in w); Z=Counter(re.search("[^aeiouy]*$",x)[0] for x in w); _ENDS["A"]={k for k,n in A.items() if n>9}; _ENDS["Z"]={k for k,n in Z.items() if n>9}
    x=b.lower(); x=x[:-1] if x[-1]=="s" and len(x)>3 else x; z=re.search("[^aeiouy]*$",x)[0]; return re.match("[^aeiouy]*",x)[0] in _ENDS["A"] and (z in _ENDS["Z"] or len(z)==2 and z[0]==z[1])
def callsign(m,b):                                                                                                 # DAVEY CROCKETT: a name beside an ordinary word in capitals is no row of letters
    if len(b)<5 or not re.fullmatch(r"(?:[BCDFGHJKLMNPQRSTVWXZ]{0,2}[AEIOUY]{1,2})+[BCDFGHJKLMNPQRSTVWXZ]{0,2}",b): return False
    w=[x[1] for x in (re.search(r"\b([A-Z]{4,}) $",m.string[:m.start()]),re.match(r" ([A-Z]{4,})\b",m.string[m.end():])) if x]
    return any(x not in ACR and not acronym(x,m.string) for x in w)
def acronym(b,line):
    if b not in _AC:                                                                                               # words with a rule of their own (GOVT, QTE, CG, SE Asia) and parts of names (VIET, TET) are no letters
        T={w for k in PH for w in k.split()}; _AC[b]=b.capitalize() in T or any(x in CW for x in (b,b.lower(),b.capitalize())) or b in "VIET CINC SE NE SW NW".split() or any(re.fullmatch(p,x) for p,_ in WORDS+ABB if len(p)<40 for x in (b,b.capitalize())) or any(re.search(rf"(?<![A-Z\\]){b}(?![A-Z])",p) for p,_ in WORDS+ABB)
    if _AC[b]: return False
    if not LEX or any(x in LEX for x in (b.lower(),b.capitalize())) or b.capitalize() in PH or re.fullmatch("[IVXLCDM]+",b): return False
    return not re.search("[AEIOUY]",b) or len(b)<7 and not sayable(b) or len(b)<6 and sum(c.islower() for c in line)>=.5*sum(c.isalpha() for c in line)
UPN={}
def upnames():                                                                                                     # names of several words, written in capitals
    if not UPN:
        UPN.update({k.upper():k for k in PH if " " in k and k!=k.upper() and k.upper() not in PH and re.fullmatch(r"[A-Za-z' ]+",k)}); UPN[""]=re.compile(r"\b("+tree([k for k in UPN])+r")\b")
    return UPN[""]
def caps(t):
    # all-capital headings and cables: ordinary words go to lower or title case, acronyms stay
    keep={"MR","DR","FWMAF","RVNAF"}|set(ACR)|{k for k in PH if k.isupper()}|{re.sub(r"\\\\.|\\?|\\W","",a) for a,_ in WORDS if a.isupper()}|{"ROLLING","THUNDER","MIG","SEA","II","III","IV","VI","VII","VIII","IX","XI","US","OK"}
    if not VIETNAM: keep-=ELSEWHERE|{"SEA"}
    if re.search(r"\b[A-Z]{2,} [A-Z]{2,}",t): t=upnames().sub(lambda m:UPN[m[0]],t)                                  # "DE SOTO", "NGUYEN CAO KY"
    shout=sum(c.isupper() for c in t)>.7*sum(c.isalpha() for c in t)
    def f(m):
        w=m[0]; b=re.sub(r"'S?$","",w)
        if b in keep or (b.endswith("S") and b[:-1] in keep) or re.fullmatch("[IVX]+",b): return w
        if len(b)>2 and re.search("[AEIOUY]",b) and INITIAL.search(t[:m.start()]) and not re.search(r"\bU\. ?[SNK]\. $",t[:m.start()]) and b.lower() not in ("and","the","for"): return ("Mc"+w[2:].capitalize() if re.match("MC[A-Z]{3}",w) else w.capitalize())        # "D. C. BUELL": a name, no row of letters
        if re.match("MC[A-Z]{4}",w) and b.capitalize() not in LEX: return "Mc"+w[2:].capitalize()                                                                        # MCCLERNAND
        if w in SMALL or w in SHORT and shout: return w.lower() if m.start() and not re.search(r"[.?!][\"')]* $",t[:m.start()]) else w.capitalize()
        if acronym(b,t) and not callsign(m,b): return "\ue001"+b+"\ue002"+w[len(b):].lower()
        return w[0]+w[1:].lower() if len(w)>2 else w
    return re.sub(r"(?<![A-Za-z0-9&\ue001])[A-Z]{2,}(?:'S)?(?![A-Za-z0-9&])",f,t)
RN={"I":"one","II":"two","III":"three","IV":"four","V":"five","VI":"six","VII":"seven"}
NMW=r"(?=\s+(?:prohibited|restricted|area|circle|circles|limit|radius|zone|buffer|Hanoi|Haiphong|Control|Restricted|Prohibited)\b)"
MA={"Jan":"January","Feb":"February","Mar":"March","Apr":"April","Jun":"June","Jul":"July","Aug":"August","Sep":"September","Sept":"September","Oct":"October","Nov":"November","Dec":"December"}
ABB=[(r"[Mm]sgs?\.? (?=\d{6}[Zz])","message "),(r"[Mm]sg\.? (?=\d)","message "),(r"msg","message"),(r"SecState","Secretary of State"),(r"DepSecDef","Deputy SecDef"),(r"SecNav","Secretary of the Navy"),
 (r"SecAF","Secretary of the Air Force"),(r"CofS Army","Chief of Staff of the Army"),(r"CofS","Chief of Staff"),(r"DepCOMUSMACV","Deputy COMUSMACV"),(r"Comte","Committee"),(r"HASC","House Armed Services Committee"),(r"DoD","DOD"),(r"ISA/JS","ISA and Joint Staff"),
 (r"RR Bridge","Railroad Bridge"),(r"Lt\.? Gen(?:\.|(?= ))","Lieutenant General"),(r"Amb\.","Ambassador"),(r"(?<!Maj\. )(?<!Brig\. )Gen\.","General"),(r"Dir\.[,\ue000]? (?=CIA|DIA|USIA)","Director, "),(r"Dept\.?(?= )","Department"),(r"W\.W\. II","World War Two"),(r"N\.J\.(?=\s+[A-Z])","New Jersey."),(r"N\.J\.","New Jersey"),(r"vs\.","versus"),
 (r"WW ?II","World War Two"),(r"WW ?I","World War One"),(r"incl\.","including"),(r"Secs?\. (?=\d)","Section "),(r"Vol\. (?=[IVX\d])","Volume "),(r"pp\. ?(?=\d)","pages "),(r"p\. ?(?=\d)","page "),(r"[Pp]ars\. ?(?=\d)","paragraphs "),(r"[Pp]ar\. ?(?=\d)","paragraph "),(r"[Aa]rts?\. ?(?=(?:\d|[IVX]+\b))","Article "),(r"Arts? (?=\d)","Article "),(r"paras\. ?(?=\d)","paragraphs "),(r"para\. ?(?=\d)","paragraph "),(r"para (?=\d)","paragraph "),(r"Phase IIA","Phase Two @A@"),(r"not advisors or AID","not advisors or A.I.D."),(r"RT(?=\d)","RT "),(r"2½","2 and a half"),(r"1/5th","one fifth"),(r"1/3d","one third")]
NUMBERED=re.compile(r"No(s?)\.")
def counts(t): return any(31<int(x)<40 or int(x)>75 for x in re.findall(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? (\d{2,3})\b(?!,? 19|,\d|/)",t))      # "May 33, June 35, August 33" counts something: no years there
def abb(t):
    t=re.sub(r"\b(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEPT?|OCT|NOV|DEC)\b(?=\.? ?\d)",lambda m:m[1].capitalize(),t)
    t=re.sub(r"\$(\d+) \(\?\) (million|billion)",r"$\1 \2 (?)",t); t=re.sub(r"(?<=\d)-n\.m\."," nautical mile",t); t=re.sub(r"\bNos\. (?=0\d)","numbers ",t); t=re.sub(r"\bNo\. (?=0\d)","number ",t)
    t=re.sub(r"(?<=\d)°(?: ?(\d\d)')? ([EW])(?:\.(?=[,)])|\b\.?)",lambda m:(f" degrees {m[1]} minutes " if m[1] else " degrees ")+{"E":"East","W":"West"}[m[2]],t)
    t=re.sub(r"\b(Mar|Apr|Jun|Jul|Sep)\. (?=\d{1,2}\b)",lambda m:MA[m[1]]+" ",t)
    t=re.sub(r"\b(late|early|mid|in|into) (Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\b\.(\s*\d)?",lambda m:f"{m[1]} {MA[m[2]]}"+(m[3] or "."),t)
    t=re.sub(r"\b(\d{1,2}) (Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\b(?!\.? ?\d)\.?",lambda m:f"{m[1]} {MA[m[2]]}",t)
    t=re.sub(r"\b(Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\b\.? (?=1[789]\d\d\b)",lambda m:MA[m[1]]+" ",t)                                            # 20 Jan 1953, Mar 1949
    t=re.sub(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept?|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December)\.? '?(3[2-9]|[4-7]\d)\b(?![,.:/-]?\d|%| ?percent)(?!\s+(?:"+UNITS+r")\b)",lambda m:m[0] if counts(m.string) else f"{MA.get(m[1],m[1])} 19{m[2]}",t)      # "Jan 62", "Dec 60" (IV.B.3)
    for a,b in ABB: t=re.sub(r"(?<![A-Za-z])"+a+(r"" if a.endswith((")","."," ","?")) else r"(?![A-Za-z])"),b,t)
    dig=lambda n:" ".join("oh" if c=="0" else card(c) for c in n)
    t=re.sub(r"\b(Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.? (?=1[89]\d\d\b)",lambda m:MA[m[1]]+" ",t)                       # "8 Sep 1964", "in Dec 1963"
    t=re.sub(r"\b(\d+) ?½",r"\1 and a half",t); t=re.sub(r"\b(\d+) ?¼",r"\1 and a quarter",t)                                      # "3½ years"
    t=re.sub(r"\b(\d{6})[Zz] (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.? (\d\d)\b",lambda m:f"{dig(m[1])} Zulu, {MA.get(m[2],m[2])} {card(m[3])}",t)
    t=re.sub(r"\b([Mm]essage) (\d+)\b",lambda m:m[1]+" "+(dig(m[2]) if len(m[2])>4 or m[2][0]=="0" else tail(m[2])),t)
    t=re.sub(r"\b(S?NIE)[- ](\d+(?:\.\d)?)/(\d{1,2})-(\d\d)\b",lambda m:f"{m[1]} {m[2] if '.' in m[2] else card(m[2])}, {card(m[3])}, {card(m[4])}",t)                          # NIE 14.3/53-61
    t=re.sub(r"\b(S?NIE|ORE|Estimates?(?: (?:Numbers?|Nos?\.))?)[- ](\d+(?:\.\d)?)-(?:(\d{1,2})(?:/(\d))?-)?(\d\d)\b",lambda m:f"{NUMBERED.sub(lambda k:'Number'+k[1],m[1])} {m[2] if '.' in m[2] else card(m[2])}, "+(card(m[3])+(f" slash {card(m[4])}" if m[4] else "")+", " if m[3] else "")+card(m[5]),t)      # SNIE 10-3-61, NIE 63.1-2/1-55
    t=re.sub(r"\bNSC (\d{2,4})(?:/(\d{1,2}))?\b(?!-\d)",lambda m:"NSC "+(cable(m[1]) if len(m[1])>2 else card(m[1]))+(f" slash {card(m[2])}" if m[2] else ""),t)
    t=re.sub(r"\b(\d+(?:\.\d+)?)\"(?= ?(?:mortars?|guns?|shells?|rockets?|howitzers?|pipe)\b)",r"\1-inch",t); t=re.sub(r"\b([1-9]\d[23])d\b",lambda m:m[1]+("nd" if m[1][-1]=="2" else "rd"),t); t=re.sub(r"\b(\d*[23])d\b",lambda m:nw(int(m[1]),to="ordinal"),t)
    t=re.sub(r"(?<![-\w'])(?<!in )([Rr])e:? (?=[A-Za-z])",lambda m:"Regarding " if m[1]=="R" else "regarding ",t)
    t=re.sub(r"\b(0\d{3,4})/(\d\d)\b",lambda m:f"{dig(m[1])}, {card(m[2])}",t)
    return re.sub(r"(\d|\bmillion|\bbillion)\s*\(\?\)",r"\1, question mark,",t)
CORPS=dict(I="First",II="Second",III="Third",IV="Fourth")
def plan(x): a,b=x.split("-"); return f"{card(a)}, {card(b)}"
def pre0(t):
    t=re.sub(r"\b(CH)?MAAG/(?=[A-Z][a-z])",r"\1MAAG ",abb(t)).replace("US/third-country","US and third-country")
    t=t.replace("struck out: & they","struck out: and they").replace("route packages I through V","route packages one through five")
    t=re.sub(r"\b(Mar|Apr|Jun|Jul|Sep)\. (?=\d{1,2}\b)",lambda m:MA[m[1]]+" ",t)
    t=re.sub(r"\b(late|early|mid|in|into) (Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\b\.(\s*\d)?",lambda m:f"{m[1]} {MA[m[2]]}"+(m[3] or "."),t)
    t=re.sub(r"\b(\d{1,2}) (Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.? (\d\d)\b(?!\d)",lambda m:f"{m[1]} {MA[m[2]]} 19{m[3]}",t)
    t=re.sub(rf"\b(\d{{1,2}} (?:{MON})) ([4-7]\d)\b(?!\d|,\d|\.\d|%|-|\s*(?:{UNITS})\b)",r"\1 19\2",t)
    t=re.sub(r"\bProject (\d{3})\b",lambda m:"Project "+tail(m[1]),t)
    t=t.replace("SEA DRAGON","Sea Dragon").replace("SEA CABIN","Sea Cabin").replace("DE-ESCALATE","De-escalate").replace("DE-ESCALATION","De-escalation").replace("RR/highway","railroad and highway").replace("Allied/enemy","Allied-to-enemy")
    t=re.sub(r"(?<=[A-Z] )A(?= [A-Z]{2,})","a",t)
    t=re.sub(r"\b(Packages?|packages?|Zones?) (\d)([a-hA-H])( and |, | or )(\d)([a-hA-H])\b",lambda m:f"{m[1]} {m[2]} @{m[3].upper()}@{m[4]}{m[5]} @{m[6].upper()}@",t)
    t=cables(t)
    t=re.sub(r"\bbetween (\d+)-(\d+)(?=\s*°| )",r"between \1 and \2",t)
    t=t.replace("Chargé","Chargé").replace("D. C. 20301","D.C.").replace("21.30°","21 degrees 30 minutes").replace("kilowatts (kw)","kilowatts").replace("165,000 kw","165,000 kilowatts")
    t=re.sub(r"\[Table: (.*)\]$",lambda m:("" if re.search(r"\b(?:[Tt]he|This|That|A|Two|Three) (?:[\w,-]+ ){0,4}(?:table|chart)s?\b",m[1][:170]) else "The table shows this. ")+m[1],t); t=re.sub(r"\[Note: (.*?)\]",r"Note: \1",t); t=re.sub(r"\[struck out: ([^\]]*)\]",r"[struck out, \1]",t)
    t=re.sub(r"\bRoute [Pp]ackages? ((?:(?:I{1,3}|IV|VI?)(?:, and |, | and |-|$|(?=\W)))+)",lambda m:m[0].split(" ",2)[0]+" "+m[0].split(" ",2)[1]+" "+re.sub(r"IV|VI?|I{1,3}",lambda k:RN[k[0]],m[1].replace("-"," through ")),t)
    t=t.replace("Packages VIA & B","Packages six @A@ and @B@").replace("IV.C.6","four, C, six")
    t=re.sub(r"\b((?:I{1,3}|IV)(?:(?:, and |, | and |, or | or | to )(?:I{1,3}|IV))+)(?= (?:Corps|CTZ(?:'?s)?)\b)",lambda m:re.sub(r"IV|I{1,3}",lambda k:CORPS[k[0]],m[1]),t)            # "II Corps" as "two corps" sounds like two of them
    t=re.sub(r"\bI Corps\b","@I@ Corps",t); t=re.sub(r"\bI CTZ\b","@I@ CTZ",t); t=re.sub(r"\b(II|III|IV) (Corps|CTZ)\b",lambda m:CORPS[m[1]]+" "+m[2],t)
    t=re.sub(r"\b(OPLAN[Ss]?|O[Pp][Pp]lans?|CONPLANs?|[Cc]ontingency [Pp]lans?|[Oo]perations? [Pp]lans?)[- ](\d\d)-(\d\d)\b((?:(?:, and |, | and | or )\d\d-\d\d\b)*)",lambda m:m[1]+" "+plan(m[2]+"-"+m[3])+re.sub(r"\d\d-\d\d",lambda k:plan(k[0]),m[4]),t); t=re.sub(r"\bOPLAN-(?=\d)","OPLAN ",t)          # a plan's number, not a range
    t=re.sub(r"\b(BLTs?|RLTs?|[Bb]attalion Landing Teams?|[Bb]attalions?) (\d)/(\d{1,2})\b(?! of\b)",lambda m:f"{m[1]} {card(m[2])} {card(m[3])}",t)
    t=re.sub(rf"\b((?:[Ll]ate|[Mm]id|[Ee]arly)[- ](?:(?:{MON})(?: 1[789]\d\d)?|1[789]\d\d))-(?=(?:late|mid|early)[- ])",r"\1, ",t)
    t=re.sub(r"\bPart (I{1,3}|IV|V)\b",lambda m:"Part "+RN[m[1]],t)
    t=re.sub(r"\((i{1,3}|iv|vi{0,3}|ix|x|xi{1,2})\)\s*",lambda m:card(roman(m[1].upper()))+", ",t); t=re.sub(r"^(i{1,3}|iv|vi{0,3}|ix|x|xi{1,2})[.)] (?=[\"'A-Z\[(])",lambda m:card(roman(m[1].upper())).capitalize()+". ",t)
    t=re.sub(rf"\b(Articles?|Chapters?|Titles?|Volumes?|Annex|Annexes|Appendix|Phases?|Programs?|Plans?|Options?|Tracks?|Stages?|Steps?|Tasks?|Series|Priority|Sections?|Parts?|Books?|Tabs?|Zones?|Regions?|Class|Category|Acts?|Points?|Schedule|Geneva|Cases?|Figures?|Tables?|Enclosures?|Exhibits?|Attachments?|Corps|Volume) ({ROM}(?:(?:, and |, | and | or | to | through |-){ROM})*)\b(?!['.-]?[A-Z\d])",lambda m:m[1]+" "+re.sub(ROM,lambda k:card(roman(k[0])),m[2].replace("-"," to ")),t)
    t=re.sub(rf"\b(Paul|Pius|Leo|Benedict|John|Louis|George|Henry|Napoleon|Elizabeth) ({ROM})\b(?![.'-]?[A-Z])",lambda m:m[0] if m[2]=="I" else f"{m[1]} the {nw(roman(m[2]),to='ordinal').capitalize()}",t)
    t=re.sub(r"(\d*\.\d+)/1\b",r"\1 to one",t); t=re.sub(r"(?<=\w) & (?=\w)"," and ",t)
    t=re.sub(r"\b(1[789]\d\d)-(1[789]\d\d)\b",r"\1 to \2",t)
    t=re.sub(r"\b(\d+)/(\d+)\s?NM\b",r"\1 and \2 nautical mile",t); t=re.sub(r"(?<=\d)\s?(?:NM\b|n\.m\.)"+NMW," nautical mile",t); t=re.sub(r"(?<=\d)NM\b"," nautical miles",t)
    t=re.sub(r"\b(\d+)-1/2-mile",r"\1 and a half mile",t); t=re.sub(r"\b(\d+)-1/3\b",r"\1 and a third",t); t=re.sub(r"\b(\d+)-2/3\b",r"\1 and two thirds",t)
    t=re.sub(r"\b(\d{3})(?=(?:,? and | or |, ?)\d{2,3}[ -]?(?:mm|MM)\b)",lambda m:tail(m[1]),t); t=re.sub(r"\b(\d+(?:\.\d+)?)[ -]?(?:mm|MM)\b(?:\.(?!\s*$|\s+[A-Z]))?",lambda m:(tail(m[1]) if re.fullmatch(r"\d{3}",m[1]) else m[1])+" millimeter",t); t=re.sub(r"\b([\d,]+) lb\. bombs",r"\1 pound bombs",t)
    t=re.sub(r"\b(\d+)d\b(?= [A-Z])",lambda m:nw(int(m[1]),to="ordinal"),t); t=re.sub(r"\bMK-(\d+)",r"Mark \1",t); t=re.sub(r"\bYAK-(\d+)",r"Yak \1",t)
    t=re.sub(r"\bF-(\d{3})([A-Z])\b",lambda m:f"@F@ {tail(m[1])} @{m[2]}@",t)
    t=re.sub(r"\b(Phases?|PHASES?|Options?|OPTIONS?|options?|Programs?|Courses?|COURSES?|courses?|course of action|Alternatives?|ALTERNATIVES?|Appendix|Annex|Package|Tab)( [\"']?)([A-H])\b(?!\.[A-Z])",lambda m:f"{m[1]}{m[2]}@{m[3]}@",t)
    t=re.sub(r"(@[A-H]@(?:, | and | or |, and |, or |/))([A-H])\b",r"\1@\2@",t); t=re.sub(r"(@[A-H]@(?:, | and | or |, and |, or |/))([A-H])\b",r"\1@\2@",t)
    t=re.sub(r"(@[A-H]@)-(\d)\b",r"\1 \2",t); t=re.sub(r"(@[A-H]@)-([A-H])\b",r"\1, @\2@",t); t=re.sub(r"(@[A-H]@)-(?=Phase|Option|Plan)",r"\1, ",t)
    t=re.sub(r"\b([A-D])[-/]([A-D]) (?=(?:formula|offer|proposition|proposal|package|plan|idea|approach)\b)",r"@\1@, @\2@ ",t)
    t=t.replace("A to Z","@A@ to @Z@").replace("than in A to raise","than in @A@ to raise").replace("as in A.","as in @A@.").replace("Constant Strategy: A. ","Constant Strategy: @A@. ")
    t=re.sub(r"\((A|B|C|D|E|F)\)\s*",r"@\1@, ",t)
    return t
OPEN=r"(?=\"?\s*$|\"?\s+(?:If|In|It|The|They|Any|While|Other|This|These|That|Those|There|Then|Thus|We|He|She|But|And|As|At|For|On|When|Where|Our|His|Such|However|No|Not|All|Each|Some|Only|Since|By|To|From|After|Before|With|An|Many|Several|Both|Yet|Nor|Nonetheless|Nevertheless|Moreover|Meanwhile|Finally|Although|Because|Even|Though|Once|Until|You|Your|What|Why|How|Who|Given|Having|Under|During|Also|Generally|Specifically|Accordingly|Consequently|Similarly|Clearly|Here|Now|Perhaps|Apparently|Subsequently|Therefore|Hence|Later|Unfortunately|Indeed|Instead|Otherwise|Furthermore|Thereafter|End of note)\b)"     # a sentence ends here: the end, or a word that opens one
STATE={"Pa":"Pennsylvania","Mass":"Massachusetts","Calif":"California","Conn":"Connecticut","Ill":"Illinois","Md":"Maryland","Tex":"Texas","Mich":"Michigan","Minn":"Minnesota","Wis":"Wisconsin","Fla":"Florida","Ga":"Georgia","Tenn":"Tennessee","Colo":"Colorado","Mo":"Missouri","Okla":"Oklahoma","Nebr":"Nebraska","Kans":"Kansas","Ariz":"Arizona","Va":"Virginia","Ala":"Alabama","Ark":"Arkansas","Vt":"Vermont","Wash":"Washington","N.H":"New Hampshire","N.Y":"New York","N.J":"New Jersey","N.C":"North Carolina","S.C":"South Carolina","R.I":"Rhode Island","W.Va":"West Virginia","Ore":"Oregon","Ind":"Indiana","Miss":"Mississippi","Mont":"Montana","Nev":"Nevada","Ky":"Kentucky","La":"Louisiana","Me":"Maine","Del":"Delaware","Wyo":"Wyoming","Iowa":"Iowa","Ohio":"Ohio","Idaho":"Idaho","Utah":"Utah","Hawaii":"Hawaii","Alaska":"Alaska","N.M":"New Mexico","N.D":"North Dakota","S.D":"South Dakota"}
DEC={"1":"tens","2":"twenties","3":"thirties","4":"forties","5":"fifties","6":"sixties","7":"seventies","8":"eighties","9":"nineties","0":"hundreds"}
INNER="illegible|unreadable|unintelligible|missing|handwritten|deleted|omitted|crossed|underlined|sanitized|printed|signed|blank|typed|original|added|emphasis|excerpt|laughter|applause|reading|continued|quote|unquote|sentence|paragraph|phrase|figure|number|garble|garbled"
INITIAL=re.compile(r"(?:^|[\s\"'(])(?:[A-Z]\. ?)+$")
def monsieur(m):                                                                                                   # "M. Bidault", but not "George M. Abbott", nor item M of a list
    a=re.search(r"([\w.'-]+)[\"',]{0,2} $",m.string[:m.start()]); w=re.match(r"(?:(?:De|Le|La|Du|de|du) )?[A-Z][a-zé]+",m.string[m.end():])[0]; n=m.string[m.end()+len(w):]
    if w in "The This That These Those There It In On At To For From By If As All No Not An And But When While Our Your We He She They".split(): return m[0]
    if INITIAL.search(m.string[:m.start()]): return m[0]                                                              # "General B. M. Prentiss"
    if a and "," in m.string[a.end(1):m.start()]: return "Monsieur "                                                 # "Jean Letourneau, M. Pignon"
    if not a: return "Monsieur " if m.start()==0 and re.match(r"(?: [a-z]|,|'s)",n) or m.string[m.start()-1:m.start()] in ("(",'"') else m[0]
    return m[0] if a[1][0].isupper() and not re.search(r"[.?!]$",a[1]) and a[1] not in "Minister President Premier Commissioner General Secretary Ambassador Chairman Director That When While If But And As By With To For From".split() else "Monsieur "
def early(t):                                                                                                      # words before a name that keep their full stop as a pause, rooms, parties, "(b)" behind the word it belongs to, ranks, "(?word)" of a radio monitor
    t=re.sub(r"\s*[\[(](?:sic|SIC|Sic)[.!]?[\])]","",t)                                                               # "[sic]" is for the eye
    t=re.sub(r"\bMessrs\. (?=[A-Z])","Messrs ",t); t=re.sub(r"\bHon\. (?=[A-Z][a-z]+ [A-Z])","Honorable ",t); t=re.sub(r"\bSt\. (?=[A-Z][a-z])","Saint ",t); t=re.sub(r"\b([Rr]oom) (\d{3,4})\b",lambda m:m[1]+" "+tail(m[2]),t)
    t=re.sub(r"\((D|R)[-., ]+([A-Z][a-z]{1,5}|N\. ?[HYJCMD]|S\. ?[CD]|R\. ?I|W\. ?Va)\.?\)",lambda m:f"({'Democrat' if m[1]=='D' else 'Republican'} of {STATE[m[2].replace(' ','')]})" if m[2].replace(" ","") in STATE else m[0],t)
    t=re.sub(r"\b([Ii]f|[Rr]eference|[Ii]tem|[Cc]ase|[Oo]ption|[Aa]lternative|[Pp]hase) \((\d{1,2}|[A-Z])\)(?= [a-z]|[.,;)]|$)",lambda m:m[1]+" "+(m[2] if m[2].isdigit() else "@"+m[2]+"@"),t)      # "If (B) should occur", "in reference (A) remains"
    t=re.sub(r"\b([Ss]tep|[Cc]ourse|Appendix|App\.?|Annex|Enclosure|Encl\.?|Tab|category in|finally) \((\d{1,2}|[a-zA-Z])\)",lambda m:m[1]+" "+(m[2] if m[2].isdigit() else ("@"+m[2].upper()+"@"))+("," if m[1]=="finally" else ""),t)
    t=re.sub(rf"\b((?:Articles?|Sections?) (?:{ROM}|\d{{1,3}})) \((\d{{1,2}}|[a-z])\)(?= [a-z]|[.,;:]|$)",lambda m:f"{m[1]}, {m[2] if m[2].isdigit() else '@'+m[2].upper()+'@'},",t)                # Article 14 (d)
    t=re.sub(r"\b([A-Za-z]{3,})\(s\)",r"\1s",t)
    t=re.sub(r"\b((?:[Ss]ub-?)?[Pp]ara(?:graph)?s?\.?) (\d{1,2})\.([a-z])\.(?!\w)",lambda m:f"{m[1]} {m[2]} @{m[3].upper()}@",t); t=re.sub(r"\b((?:[Ss]ub-?)?[Pp]ara(?:graph)?) ([a-z])\.\((\d{1,2})\)",lambda m:f"{m[1]} @{m[2].upper()}@ {m[3]}",t)
    t=re.sub(r"\b(\d{1,2}) ?-?([a-z]) ?\((\d{1,2})\)",lambda m:f"{m[1]} @{m[2].upper()}@ {m[3]}",t)
    t=re.sub(r"\b([Ss]ub-?paragraph) (\d{1,2}) ?-?([a-z])\b",lambda m:f"{m[1]} {m[2]} @{m[3].upper()}@",t)
    t=re.sub(r"\b(\d{1,2}) (Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.? (?=\d{4}\b)",lambda m:f"{m[1]} {MA[m[2]]} ",t)
    for a,b in ((r"\bGp\. ?Capt(?:ain\b|\.)","Group Captain"),(r"\bWg\. ?Cdr\.","Wing Commander"),(r"\bR(?:adm|ADM)\.? (?=[A-Z])","Rear Admiral "),(r"\bV(?:adm|ADM)\.? (?=[A-Z])","Vice Admiral "),(r"\bBrig\. (?=General [A-Z])|\bBrig\. (?!Gen)(?=[A-Z][a-z]+)","Brigadier ")): t=re.sub(a,b,t)
    t=re.sub(r"\bFYI\.? (?=[A-Z][a-z]+ )","FYI. ",t); t=re.sub(r"^((?:\d{1,2}:\d\d|\d{1,2}) [ap]\.m\.) (?=[A-Z])",r"\1. ",t); t=re.sub(r"\s\((?:TS|U)\)(?=[\s,.;:]|$)","",t)                             # "10:00 a.m. Lodge and Felt meet"; marks of secrecy
    t=re.sub(r"^((?:[A-Z]\. ){2,})(?=[A-Z][a-z]+)",lambda m:m[1].replace(" ","")+" ",t)                                              # "V. P. Mock, Chairman": no letter of a list
    t=re.sub(r"(?<![\d:.,])(\d{1,2}(?:\.\d+)?):(\d{1,2}(?:\.\d+)?)(?![\d:]| ?[AaPp]\.?[Mm])(?=[ ,.;)](?!\d))",lambda m:m[0] if re.fullmatch(r"\d\d",m[2]) else f"{m[1]} to {m[2]}",t)                      # 2:1, 1:5.6
    return re.sub(r"\(\?([A-Za-z][^()\n]*)\)",r"\1",t)
def once(m):                                                                                                       # "forty-five (45) districts", "eighty (80)": the figure in brackets only repeats the words before it
    k=num(m[2]); return m[1] if m[1].lower().replace("-"," ").endswith(k.replace("-"," ")) else m[0]
PARTY=r"(?:U\.S\.|US|GVN|DRV|UK|VC|NVA|NLF|USSR|RVNAF|RVN|JGS|MACV|ARVN|SVN|NVN|CPR|PRC|ROK|GOI|GRC|SEATO|NATO)"
def names(t):                                                                                                      # "US-GVN" melts to "USGVN": two parties are "US and GVN"; "GVN-sponsored" gets a gap
    for _ in "12": t=re.sub(rf"(?<![\w-])({PARTY})-(?={PARTY}(?![\w-]))",r"\1 and ",t)
    return re.sub(rf"(?<![\w-])({PARTY}|JCS|CIA|AID)-(?=[a-z]{{3,}}(?:ed|ing|wide|like)\b)",r"\1 ",t)
def tidy(t):                                                                                                       # what trips the rules below: abbreviations before a comma, decades, short words in square brackets, spellings of the time
    t=re.sub(rf"(?<=[a-z],) ?({'|'.join(re.escape(k) for k in STATE)})\.(?=(,)|(\s*$)|\s+[A-Za-z(\"]|[;:)])",lambda m:" "+STATE[m[1]]+("." if m[3] is not None or (not m[2] and ENDS.match(t,m.end())) else ""),t)
    t=re.sub(r"(?<![A-Za-z.])((?:[A-Z]\.){3,})(?=,)",lambda m:m[1].replace(".","") if m[1].replace(".","") in ACR else "\ue001"+m[1].replace(".","")+"\ue002",t)
    for a in ("D.C.","U.N.","U.K."): b=a.replace(".",""); t=re.sub(r"(?<![A-Z.])"+re.escape(a)+OPEN,b+".",t); t=re.sub(r"(?<![A-Z.])"+re.escape(a)+r"(?![A-Z]\.)",b,t)
    t=re.sub(r"(?<![A-Za-z.])(?<!\. )([A-Z])\.([A-Z])\.(?=,)",lambda m:m[0] if m[0]=="U.S." else f"@{m[1]}@ @{m[2]}@",t); t=re.sub(r"(?<=[A-Za-z])\.,",".\ue000",t)                      # "9th Inf. Div., moved": the comma stays, the full stop goes
    t=re.sub(r"\$([\d,.]+) (million|billion|trillion)s\b",r"$\1 \2",t)
    t=re.sub(r"\b(1[789]\d)0'?s\b",lambda m:card(m[1][:2])+" "+DEC[m[1][2]],t); t=re.sub(r"(?<!\w)'([2-9])0'?s\b",lambda m:DEC[m[1]],t)
    t=re.sub(r"\b((?:[Ee]arly|[Mm]id|[Ll]ate)[- ]|(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Mm]y|[Oo]ur) )([2-9])0'?s\b",lambda m:m[1]+DEC[m[2]],t)                                         # "the early 60's"
    t=re.sub(r"(?<!\w)'(\d\d)-'?(\d\d)\b",lambda m:card(m[1])+" to "+card(m[2]),t)
    t=re.sub(r"(?i:world wars) I and II\b","World Wars One and Two",t); t=re.sub(r"(?i:world war) (I{1,3})\b(?!')",lambda m:"World War "+("One","Two","Three")[len(m[1])-1],t)
    t=t.replace("MacArthur II","MacArthur the Second"); t=re.sub(r"\bFY-(?=\d)","FY ",t)
    t=re.sub(rf"\b((?:Articles?|Sections?|Chapters?|[Pp]aragraphs?|Annex|Rule) (?:{ROM}|\d{{1,3}}))\((\d{{1,2}}|[a-z])\)",lambda m:f"{m[1]}, {m[2] if m[2].isdigit() else '@'+m[2].upper()+'@'},",t)
    t=re.sub(r"\bNSC Action(s?)((?: Nos?\.)?) (\d{3,4})(?:-([a-z])\b)?",lambda m:f"NSC Action{m[1]}{' number' if m[2] else ''} {cable(m[3])}"+(f" @{m[4].upper()}@" if m[4] else ""),t)
    t=re.sub(r"(?<![\w.,$/-])(\d{1,2})-([a-z])\((\d{1,2})\)(?:-?\(([a-z])\))?",lambda m:f"{m[1]} @{m[2].upper()}@ {m[3]}"+(f" @{m[4].upper()}@" if m[4] else ""),t)                        # paragraph 4-c(2)-(a)
    t=re.sub(r"\b((?:[Ss]ub-?)?[Pp]ar(?:a|as|s|agraphs?)?\.?|[Ii]tems?|[Ss]ections?|[Pp]oints?) (\d{1,2})-([a-z])\b(?![-\w])",lambda m:f"{m[1]} {m[2]} @{m[3].upper()}@",t)      # paragraph 4-c
    for _ in "123": t=re.sub(r"(@[A-Z]@(?:,|,? and|,? or| through| to) )(\d{1,2})-([a-z])\b(?![-\w])",lambda m:f"{m[1]}{m[2]} @{m[3].upper()}@",t)
    t=re.sub(r"(?<![\w.,$/-])(\d{1,2}[a-l])\((\d{1,2})\)",r"\1 \2",t); t=re.sub(r"(?<![\w.,$/-])(\d{1,2})([a-l])(\d)?\b(?![\w-])(?!(?<=[23]d) (?:[A-Z]|\w+ [A-Z]))",lambda m:m[0] if m[2]=="d" and m[1][-1] in "23" and not m[3] and m[1] not in ("12","13") else f"{m[1]} @{m[2].upper()}@"+(f" {m[3]}" if m[3] else ""),t)      # subparagraphs 6d, 7f and 10c
    t=re.sub(r"(?<=[\w.] )\[((?:[A-Z][\w.]*)(?: [A-Z][\w.]*){0,2})\] (?=[A-Z][a-z])",lambda m:m[0] if m[1].lower() in INNER.split("|") or re.search(r"[A-Z]{2,} $",t[:m.start()]) else m[1]+" ",t)                          # General [Vo Nguyen] Giap
    t=re.sub(rf"(?<=[A-Za-z] )\[(?!(?:{INNER})\])([a-z]{{3,14}})\](?= [a-z])",r"\1",t); t=re.sub(r"(?<=\w )\[((?:[a-z]+ ){1,3}(?:the|a|an|is|are|was|were|of|to|in|be|been|has|have|had|that|and|or|by|for|on))\](?= \w)",r"\1",t)       # those two [powers] should; [which is]
    t=re.sub(rf"(?:(?<=\w )|(?<=^)|(?<=^\"))\[(?!(?:[a-z' ]*\b(?:{INNER})\b))((?:[a-z']+ ){{0,4}}[a-z']+)\](?= \w)",r"\1",t)       # [that will] threaten, [his requested] forces
    t=re.sub(r"\(((?:\d{1,2}/\d{1,2}/\d\d, )+\d{1,2}/\d{1,2}/\d\d)\)",dates,t)
    t=re.sub(r"(?:(?<=^)|(?<=\s)|(?<=[(\"]))M\. (?=(?:(?:De|Le|La|Du|de|du) )?[A-Z][a-zé]{2,})",monsieur,t)
    for a,b in SPELL: t=re.sub(rf"\b{a}\b",b,t)
    return t
SPELL=[(r"([Kk])idnap(ed|ing|er|ers)",r"\1idnapp\2"),(r"([Nn]on|[Uu]n)?([Aa])line(d|ment|ments)",lambda m:(m[1] or "")+m[2]+"lign"+(m[3] if m[3]!="d" else "ed")),(r"([Cc])ochair(man|men)",r"\1o-chair\2"),(r"([Ll]ong|[Ss]hort)run",r"\1-run"),(r"frontlines","front lines"),(r"[Mm]ontagnards","Montagnards"),(r"[Ii]ndo[- ]?[Cc]hina","Indochina"),(r"[Ii]ndo[- ]?[Cc]hinese","Indochinese"),(r"Viet-Cong","Viet Cong"),(r"Viet-Minh","Viet Minh"),(r"Viet[- ]Namese","Vietnamese"),(r"Viet-Nams","Vietnams"),(r"Dien-[Bb]ien-[Pp]hu","Dien Bien Phu"),(r"enroute","en route"),(r"([Dd])eescalat(e|ed|es|ing|ion|ory)",r"\1e-escalat\2"),(r"Baodai","Bao Dai")]
def dates(m):                                                                                                      # "(6/29/66, 7/9/66)", the study's references to its own chronology: "see June 29 and July 9, 1966"
    D=[x.split("/") for x in m[1].split(", ")]
    if any(not 0<int(a)<13 for a,_,_ in D) or len({y for _,_,y in D})>1: return m[0]
    d=[f"{MN[int(a)-1]} {b}" for a,b,_ in D]; x=" and ".join(d) if len(d)==2 else ", ".join(d[:-1])+", and "+d[-1]
    return ("(See " if re.search(r"[.?!][\"']?\s*$",m.string[:m.start()]) else "(see ")+x+f", 19{D[0][2]})"
def pre(t):
    for a,b in FIRST: t=t.replace(a,b)
    t=re.sub(r"\b(JAN|FEB|MAR|APR|JUN|JUL|AUG|SEPT?|OCT|NOV|DEC)\b\.?(?= \d{1,2}\b(?!\d|[:.]\d))|(?<=\d )(JAN|FEB|MAR|APR|JUN|JUL|AUG|SEPT?|OCT|NOV|DEC)\b",lambda m:MUP[m[1] or m[2]],t)
    t=re.sub(r"\bNO\. ?(?=\d)","number ",t); t=re.sub(r"\b(II|III)([A-D])\b",lambda m:("Two" if m[1]=="II" else "Three")+f" @{m[2]}@",t)
    t=re.sub(r"\bPOL(?= (?:ICC|Amb|Rep|Del|Govt|FonMin|Foreign|Embassy|Charge))","Polish",t)
    t=re.sub(r"(\d,\d00) \((\d[^()]*)\)",r"\1: \2,",t)                          # "184,000 (5 divisions ...)" was heard as 184,005
    t=re.sub(r"\b([Tt])el(s?)\.? (?=(?:Nos?\.? )?\d)",lambda m:m[1]+"elegram"+m[2]+" ",t)                           # "tel 1951", "Paris Tel. 4591"
    t=re.sub(r"\b([Pp])ara(s?)\.? ?(?=\d)",lambda m:m[1]+"aragraph"+m[2]+" ",t); t=re.sub(r"\b([Pp])ar(s?)\. ?(?=\d)",lambda m:m[1]+"aragraph"+m[2]+" ",t)      # "(Paras. 7-11, 13-16)", "Para 4"
    if CABLE: t=expand(t)
    t=tidy(names(early(t)))
    t=re.sub(r"(?<=[\w%])(?<! and)(?<! or)(?<! in) (?=\([1aA]\) \w)",", ",t); t=re.sub(r"(?<=[\w%])(?<! and)(?<! or)(?<! in)(?<! of)(?<! to)(?<! by)(?<! for)(?<! the)(?<! with)(?<! from)(?<! on)(?<! at)(?<! as)(?<! both)(?<! item)(?<! items)(?<! point)(?<! points)(?<! paragraph)(?<! paragraphs)(?<!\bIf)(?<! if)(?<! reference)(?<! subparagraph)(?<! subparagraphs)(?<! Article)(?<! Item)(?<! Section) (?=\((?:[2-9]|1\d|[b-fB-F])\) \w)","; ",t)      # "required (1) US withdrawal", "withdrawal (B) peace": a breath before the number
    t=re.sub(r"^(\"?(?:\d{1,2}|[A-Za-z])\.) \.{3,}\s*([a-z])",lambda m:m[1]+" "+m[2].upper(),t)                                                                                                       # "2. ... we wish"
    t=re.sub(r"\s+--\s+\"(?=[A-Z][a-z]+ )",': "',t)                                                    # a dash before a quotation
    t=re.sub(r"^(\"?[A-Z][^.?!:;,\n]{3,45}?)\s+--\s+(?=[A-Z][a-z])",r"\1: ",t)                    # a run-in heading: "PROVN -- As early as ..."
    t=re.sub(r"^\"\s*(?=(?:[IVX]+|[A-Za-z]|\d{1,2})\. )","",t)
    t=re.sub(r"^\"\s*(?=\((?:\d{1,2}|[A-Za-z])\) )","",t); t=re.sub(r"^\(([a-hj-uw-zA-HJ-UW-Z])\)\s+(?=[\"']?[A-Z\[])",lambda m:f"@{m[1].upper()}@. ",t)      # an item that opens a paragraph: '"(1) Both the plan', "(a) A program": a full stop after the number or letter
    t=re.sub(r"^\[Table: (?!(?:The|This|That|A|Two|Three) (?:[\w,-]+ ){0,4}(?:table|chart)s?\b)(?=.*\b[Tt]he table\b)(.*)\]$",r"Table: \1",t)
    t=re.sub(r"[:;,]\]$","]",t); t=re.sub(r"^\[Note: (.*)\]$",lambda m:"Note: "+m[1]+("" if re.search(r"[.?!][\"')\]]*$",m[1]) else ".")+" End of note.",t); t=re.sub(r"^\[Figure: (.*)\]$",r"\1",t)
    t=re.sub(r"(?<=\d)\(([A-Za-z])\)\((\d{1,2})\)",lambda m:f" @{m[1].upper()}@ {m[2]}",t); t=re.sub(r"(?<=\d)\(([A-Za-z])\)",lambda m:f" @{m[1].upper()}@",t); t=re.sub(r"(?<![-\w])(\d{2,3})([A-H])\b",lambda m:f"{tail(m[1])} @{m[2]}@",t)
    t=re.sub(r"(?<=\d)\s+-\s+(?=\d)"," to ",t); t=re.sub(rf"\b({MON})\s+-\s+(?=\d)",r"\1 to ",t)
    t=pre0(t)
    t=t.replace("''",'"').replace("½","1/2").replace("¼","1/4")
    t=re.sub(r"^("+ROM+r")\. (?=[\"'A-Z])",lambda m:f"{card(ROMAN[m[1]]).capitalize()}. " if m[1] in ROMAN else m[0],t)
    t=re.sub(r"^([A-Z])\. (?=[\"'A-Z\[(])(?![A-Z]\. )",lambda m:f"@{m[1]}@. ",t)
    t=re.sub(r"(?<![\d/])(1[0-2]|[1-9])/([12]?\d|3[01])\s?-\s?(1[0-2]|[1-9])/([12]?\d|3[01])/([4-7]\d)(?![\d/])",lambda m:f"{MN[int(m[1])-1]} {m[2]} to {MN[int(m[3])-1]} {m[4]}, 19{m[5]}",t)       # 11/30-12/4/66
    t=re.sub(r"(?<![\d/])(1[0-2]|[1-9])/([12]?\d|3[01])\s?-\s?([12]?\d|3[01])/([4-7]\d)(?![\d/])",lambda m:f"{MN[int(m[1])-1]} {m[2]}-{m[3]}, 19{m[4]}",t); t=re.sub(rf"\b({MON}) (\d{{1,2}})/([4-7]\d)\b",r"\1 \2, 19\3",t)          # 12/15-19/66, May 21/66
    t=re.sub(r"\b(Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec) (?=\d{1,2}(?:st|nd|rd|th)?\b(?![:.]\d|,\d{3}))",lambda m:MA[m[1]]+" ",t)
    t=re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d\d)\b",lambda m:f"{MN[int(m[1])-1]} {m[2]}, 19{m[3]}" if 0<int(m[1])<13 else m[0],t); t=re.sub(rf"(?<=\d)\s?-\s?(?=(?:{MON})\b)"," to ",t)
    t=re.sub(r"\b(\d+)-(\d+)\s*°",r"\1 to \2 degrees",t); t=re.sub(r"(\d+)°\s*(\d+)'",r"\1 degrees \2 minutes",t); t=re.sub(r"\s*°"," degrees",t); t=re.sub(r"degrees N\b\.?","degrees North",t)
    t=re.sub(r"degrees (?=area|line|belt|zone|limit|restriction|cut-?off|bombing|parallel)","degree ",t)
    for a,b in (("Jan.","January"),("Feb.","February"),("Aug.","August"),("Sept.","September"),("Oct.","October"),("Nov.","November"),("Dec.","December")): t=re.sub(r"\b"+re.escape(a)+r"(?=\s*\d)",b,t); t=re.sub(r"(?<=\d )"+re.escape(a),b,t)
    t=re.sub(r"(?<=\d) ?([AP])M\b(?!\.?[A-Z])",r" \1.M.",t); t=re.sub(r"(?<=\d) ?([ap])m\b",r" \1.m.",t)                                                        # 4 PM is an hour, not the Prime Minister
    t=re.sub(r"\b(\d{6}) ?(?:Z\b|Zulu\b)",lambda m:" ".join("oh" if c=="0" else card(c) for c in m[1])+" Zulu",t)                             # 112300Z: day, hour, minute
    t=re.sub(r"\b([01]\d|2[0-4]):?([0-5]\d) ?(Z|Zulu|GMT|EST|EDT|hours|hrs|local|Local|(?:Saigon|Washington|Hanoi|Paris|London|Moscow|Eastern|Rangoon)(?:[- ][Tt]ime)?)\b",lambda m:clock(m[1],m[2])+" "+{"Z":"Zulu","hrs":"hours"}.get(m[3],m[3]),t)
    t=re.sub(r"\b(0\d):?([0-5]\d)\b(?![-/\d])",lambda m:clock(m[1],m[2]),t); t=re.sub(r"\b(1[3-9]|2[0-4]):([0-5]\d)\b",lambda m:clock(m[1],m[2]),t)                    # 0215, 15:00, 21:05
    t=re.sub(rf"\b([Aa]t) (1\d|2[0-4])([0-5]\d)\b(?!,\d|\.\d|-|\s*(?:{UNITS})\b)",lambda m:m[0] if m[3]=="00" and m[2] in ("10","20") else f"{m[1]} {clock(m[2],m[3])}",t)
    t=re.sub(r"\b(\d{1,2}):00(?= ?(?:[apAP]\.|@[AP]@))",r"\1",t); t=re.sub(r"\b(\d{1,2}):00\b",r"\1 o'clock",t); t=re.sub(r"\b(\d{1,2}):(\d\d)\b",lambda m:card(m[1])+(" oh " if m[2][0]=="0" else " ")+card(m[2]),t); t=re.sub(r"(?i)\ba\.m\.","@A@ @M@",t); t=re.sub(r"(?i)\bp\.m\.","@P@ @M@",t)
    t=re.sub(r"\b(JCSM|CM)[- ](\d{3,4})-(\d\d)\b",lambda m:f"{m[1]} {tail(m[2])}, {card(m[3])}",t)
    t=re.sub(r"\b(\d+)-1/2\b",r"\1 and a half",t); t=t.replace("1/2","one half").replace("1/3","one third").replace("1/4","one quarter").replace("3/4","three quarters")
    t=re.sub(r"(\d*)\.(\d+)\s*%",lambda m:dec(m[1],m[2])+" percent",t)
    M="(million|billion|thousand|trillion)"; t=re.sub(r"(\$[\d,.]+)-"+M,r"\1 \2",t)
    t=re.sub(r"\$(\d[\d,]*(?:\.\d+)?) (to|or) \$?(\d[\d,]*(?:\.\d+)?) "+M,lambda m:" ".join([num(m[1]) if "." not in m[1] else dec(*m[1].split(".")),m[2],num(m[3]) if "." not in m[3] else dec(*m[3].split(".")),m[4],"dollars"]),t)      # "$30 to $40 million", "$3.5 or 4 billion"
    t=re.sub(r"\$(\d[\d,]*(?:\.\d+)?)\s*-\s*\$?(\d[\d,]*(?:\.\d+)?) "+M,lambda m:f"{amount(m[1])} to {amount(m[2])} {m[3]} dollars",t)      # "$1.5-2 billion"
    t=re.sub(r"\$([\d,]+)\.(\d+) "+M,lambda m:f"{dec(m[1],m[2])} {m[3]} dollars",t); t=re.sub(r"\$([\d,]+) "+M,lambda m:f"{num(m[1])} {m[2]} dollars",t)
    t=re.sub(r"\$1 worth","one dollar's worth",t); t=re.sub(r"\$(\d+)\.(\d)(?!\d)",lambda m:f"{num(m[1])} dollars and {card(m[2]+'0')} cents",t); t=re.sub(r"\$(\d+)\.(\d\d)(?!\d)",lambda m:f"{num(m[1])} dollars and {card(m[2])} cents",t)
    t=re.sub(r"\$(\d+(?:,\d{3})*)",lambda m:num(m[1])+(" dollar" if m[1]=="1" else " dollars"),t); t=money(t)
    def rng(m):
        a,b=m[1],m[2]
        if "," not in a and b.endswith(",000") and int(a)<int(b.split(",")[0]): return f"{num(a)} to {num(b)}"
        return f"{num(a)} to {num(b)}"
    t=re.sub(r"\b(\d{1,3}(?:,\d{3})*)\s*-\s*(\d{1,3}(?:,\d{3})+)\b",rng,t)
    t=re.sub(r"\b([2-9]\d{3})-([2-9]\d{3})\b(?!-)",r"\1 to \2",t)
    t=re.sub(r"#\s*(\d+)",r"number \1",t); t=re.sub(r"\bNos?\.\s*(?=\d)|(?<=[a-z,(] )no\. (?=\d)","number ",t)
    t=re.sub(r"(?<=[\d\s])n\.m\.",lambda m:"nautical miles"+("." if ENDS.match(m.string,m.end()) else ""),t); t=re.sub(r"(?<=\d) ?NM\b"," nautical miles",t)
    t=re.sub(r"\s*/\s*(month|day|week|year|hour|man|mission|sortie)\b",r" per \1",t); t=re.sub(r"\bFY ?(\d\d)\b(?!\d)",r"FY \1",t)
    t=re.sub(r"\b(NSAM|Task Force|Group|Division) (\d{3,4})\b(?!,\d)",lambda m:f"{m[1]} {tail(m[2])}",t)
    t=re.sub(r"\bB-52s\b","B-52's",t)
    # aircraft, bombs, missiles: letters, then the figure the way it is said
    def ac(m):
        if m[1] in ("RT","JCSM","CM","NSAM","SNIE"): return m[0]
        w="MIG" if m[1] in ("MIG","MiG") else " ".join(f"@{c}@" for c in m[1])
        n=tail(m[2]); q=(" "+(f"@{m[3]}s@" if m[4] else f"@{m[3]}@")) if m[3] else ""                # "A-4Ds": the plural s belongs to the letter
        if m[4]: n=n+("es" if n.endswith("x") else "s") if not q else n
        if m[4] and n.endswith("ys"): n=n[:-2]+"ies"
        return f"{w} {n}{q}"
    t=re.sub(r"\b(MIG|MiG|SA|BLU|CBU|[A-Z]{1,2})-(\d{1,3})([A-Z])?('?s)?\b(?!-)",ac,t)
    t=re.sub(r"(@[A-H]@)\s*/\s*(?=[A-Z][a-z])",r"\1 and ",t); t=re.sub(r"(?<=\w)/(?=@)"," ",t); t=re.sub(r"\b(\d)([A-H])\b",lambda m:f"{m[1]} @{m[2]}@",t)
    t=re.sub(r"(?<![\d.,])(\d+)\.(\d+)(?!\d|\.\d|,\d)",lambda m:dec(m[1],m[2]),t)
    t=caps(t); t=t.replace("@/@","@ or @"); t=re.sub(rf"\b({MON})-({MON})\b",r"\1 to \2",t); return re.sub(r":\s*\"?\s*\.{2,}\s*",": ",t)
ROMAN={r:roman(r) for r in "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV".split()}
def half(t):                                                                                                       # "proposed: a) cessation ..., b) policing ...; 1) ..., 2) ...": a letter or number with half a bracket opens an item
    def f(m):
        x=t[:m.start()]
        d=0
        for c in x: d=d+1 if c=="(" else max(0,d-1) if c==")" else d                                             # open brackets only: the half bracket of "3) How can ..." closes nothing
        if d: return m[0]                                                                  # the end of an ordinary bracket: "(Plan A) is"
        k=f"@{m[1].upper()}@" if m[1].isalpha() else card(m[1]); k=k if m[1].isalpha() or not re.search(r"(?:^|[.:;?!]) *$",x) else k.capitalize()
        return k+(", " if t[m.end():m.end()+1].islower() else ". " if re.search(r"(?:^|[.:;?!]) *$",x) else ", ")
    return re.sub(r"(?<![\w(.,$-])(\d{1,2}|[a-hA-H])\)\s+(?=[\"'A-Za-z])",f,t)
TIMES=set("Washington Saigon Paris Hanoi British London Stockholm Moscow Tokyo Geneva Local Standard Daylight Eastern Pacific Greenwich Central Governor Ambassador General President Secretary Minister Senator Admiral Colonel Premier Prime Chairman Foreign Under Assistant Deputy Mister Mr Mrs Dr".split())
def noon(m): w=m[2]; return m[1]+("." if w.lower() in COMMON and w not in TIMES and w not in MN else "")+m[0][len(m[1]):]
def items(t):                                                                                                      # "recommended (1) a small staff (2) two officers": without a mark before them the items run together
    if "(1)" not in t or "(2)" not in t: return t
    return re.sub(r"([\w\]\)\"']+) \((\d{1,2})\) ",lambda m:m[0] if m[1].lower() in ("and","or","but","of","to","in","points","paragraphs","items") or re.search(r"[,;:.?!][\"')\]]*$",m.string[:m.end(1)]) else f"{m[1]}{',' if m[2]=='1' or m[1]=='finally' else ';'} ({m[2]}) ",t)
NUM1="one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[a-z]+teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|[a-z]+teenth|(?:twen|thir)tieth"
def opens(t):                                                                                                      # "October 16, 1951. 60,000 draftees reported": a figure that opens a sentence gets a capital, or the pause before it is lost
    t=re.sub(r"^([A-Z])\. (?=[\"'(\[\ue001]?[A-Z])(?![A-Z]\. )",lambda m:f"\ue001{m[1]}\ue002. ",t)                              # "C. Military.": the letter of a list keeps its full stop in the sound
    t=re.sub(rf"^(?:\ue001([A-Z])\ue002|([A-Z]))\. ({NUM1})\. (?=[A-Z])",lambda m:f"\ue001{m[1] or m[2]}\ue002. {m[3].capitalize()}. ",t)                          # "A. 1. React with force": two labels
    t=re.sub(rf"^((?:\ue001[A-Z]\ue002|(?i:{NUM1}))\.) ([a-z])",lambda m:m[1]+" "+m[2].upper(),t)                                    # "2. omission": a label keeps its stop only before a capital
    return re.sub(rf"(?<=[A-Za-z][A-Za-z\ue002][.?!] )(?<!vs\. )(?<!pp\. )(?<!et al\. )(?<!prox\. )({NUM1})\b",lambda m:m[1].capitalize(),t)
ENDS=re.compile(OPEN.replace("(?:If|","(?:I(?! Corps| CTZ)|If|"))
def stop(m,r):                                                                                                     # "a note from the Govt. I said": the full stop of the abbreviation is the end of the sentence too
    x=r(m) if callable(r) else m.expand(r); return x+"." if m[0].endswith(".") and not x.endswith(".") and (ENDS.match(m.string,m.end()) or CABLE and re.fullmatch("(?i)governments?|departments?",x) and re.match(r"\s+[\"(]?[A-Z]",m.string[m.end():])) else x
MUP={k.upper():v for k,v in MA.items()}
def signs(t):                                                                                                      # signs between figures and letters: D+40, 150+, $.8 million, US$ 114.5 m, R&D, a = b, .45, 300km, 6/9ths, 40/50 thousand
    t=re.sub(r"\b(\d{1,3})([a-z])\((\d{1,2})\)",lambda m:f"{m[1]} @{m[2].upper()}@ {m[3]}",t); t=re.sub(r"^\((Text|Excerpts?|An? [A-Z][a-z]+)\) (?=[A-Z])",r"\1. ",t)
    t=re.sub(r"\b[Nn](?:iact|IACT)( \d{3,4})?\b",lambda m:("Night action" if m[0][0]=="N" else "night action")+(", "+cable(m[1].strip()) if m[1] else ""),t)
    t=re.sub(r"\b([JGS])-?([1-6])\b(?!-\d|/)",r"@\1@ \2",t); t=re.sub(r"\bAC&W\b","@A@ @C@ and @W@",t); t=re.sub(r"\b([A-Z])&([A-Z])\b",r"@\1@ and @\2@",t)
    t=re.sub(r"\b([DHM]) ?\+ ?(\d+)\b",r"@\1@ plus \2",t); t=re.sub(r"(?<=\d) \+ (?=\d)"," plus ",t); t=re.sub(r"(?<=\d)\+(?=[\s.,;)]|$)"," plus",t)
    t=re.sub(r"(?<=\S) = (?=\S)"," equals ",t); t=re.sub(r" ?± ?(?=\d)"," plus or minus ",t)
    t=re.sub(r"\bUS\$ ?(?=[\d.])","$",t); t=re.sub(r"(\$[\d,]*\.?\d+) ?[mM]\b(?!\.\w)",r"\1 million",t)
    t=re.sub(r"\$\.(\d+) (million|billion)",lambda m:"zero point "+" ".join(card(c) for c in m[1])+f" {m[2]} dollars",t)
    t=re.sub(r"(?:(?<=^)|(?<=[\s(]))\.(\d\d)(?=[ -]?cal)",lambda m:card(m[1]),t)
    t=re.sub(r"(?:(?<=^)|(?<=[\s(]))\.(\d{1,3})(%|(?=[\s,;)]|\.(?:\s|$)|$))",lambda m:"zero point "+" ".join(card(c) for c in m[1])+(" percent" if m[2] else ""),t)
    t=re.sub(r"(?<=\d) ?km\b(?:\.(?=\s+[a-z]))?"," kilometers",t); t=re.sub(r"\b(\d{1,2})/(\d{1,2})(?:ths?|rds?|nds?)\b",lambda m:f"{card(m[1])} {nw(int(m[2]),to='ordinal')}"+("" if m[1]=="1" else "s"),t)
    t=re.sub(r"\b(\d0)/(\d0)(?= (?:thousand|million|billion|per ?cent)\b)",r"\1 to \2",t); t=re.sub(r"\b(\d0)/(\d0),000\b",r"\1 to \2 thousand",t)
    t=re.sub(r"\b(1[0-2]|[1-9])/([12]?\d|3[01])(?=(?: and (?:1[0-2]|[1-9])/(?:[12]?\d|3[01]))? (?:telecons?|memcons?|phone|letter|memo|meeting)\b)",lambda m:"January February March April May June July August September October November December".split()[int(m[1])-1]+" "+m[2],t)
    return re.sub(r"\b([Aa])ppr\.?(?= (?:by|\d))",r"\1pproved",t)
def cablegram(t):                                                                                                  # "not rpt not", "no repeat no", "30. a. If", "FYI"
    t=re.sub(r"\s*\((?:[Rr]epeat|[Rr]pt|RPT|REPEAT) ([A-Za-z]+(?: [a-z]+)?)\)(?=([.,;:)\"]?))",lambda m:f", repeat {m[1]}"+("" if m[2] else ","),t)
    t=re.sub(r"\b([A-Za-z]+),? (?:rpt|RPT|repeat) (?i:(\1))\b(?=([.,;:)\"]?))",lambda m:f"{m[1]}, repeat {m[2]}"+("" if m[3] else ","),t)
    return re.sub(r"^(\"?\d{1,3}\.) ([a-h])\. (?=[\"'A-Z\[(])",lambda m:f"{m[1]} @{m[2].upper()}@. ",t)
TIED=re.compile(r"(?i)\b(?:arrows?|strings?|bowstrings?|violins?|fiddles?|cellos?|ribbons?|tied?|ties|tying|knots?|hair|archers?|quivers?|crossbows?|rosin|shoot|shooting|yew|lace|satin|silk|necktie|cravat|sash|windows?|legs?|longbow)\b")
def bows(t):                                                                                                       # "bow" is said as in "bough" for ships and for manners, as in "go" for arrows, fiddles and ribbons: the voice takes the second for every noun
    def f(m):
        a=t[max(0,m.start()-120):m.end()+120]; return m[0] if TIED.search(a) else f"[{m[0]}](/bˈW{'z' if m[0][-1]=='s' else ''}/)"
    return re.sub(r"(?<![\w\[-])[Bb]ows?\b(?![-'’\]])",f,t)
def say(t):
    t=everyday(t,not VIETNAM,STERLING)
    t=re.sub(r"\b([A-Z]{3,} [A-Z]{3,}) (I{1,3}|IV|VI{0,3}|IX|X)\b(?=[,.;:)]|$| (?:and|or|was|were|is|had|on|in|to|strikes?|programs?|operations?|raids?)\b)",lambda m:m[1]+" "+card(roman(m[2])).capitalize(),t)
    t=re.sub(r"((?:\b[A-Za-z-]+ ){0,4}\b[A-Za-z-]+) \((\d{1,3}(?:,\d{3})*)\)(?=[ .,;])",once,cablegram(t))
    t=signs(t)
    t=re.sub(r"\b(\d+(?:\.\d+)?):1\b(?![\d:])",r"\1 to 1",t); t=re.sub(r"\s*\(-\)",", without some of its units,",t); t=re.sub(r"\s*\(\+\)",", reinforced,",t); t=re.sub(r"\bw/ ?(?=[A-Za-z])","with ",t); t=re.sub(r"(?<=[A-Za-z.])/(?=\d{1,3}(?:st|nd|rd|th|d)\b)"," and ",t); t=re.sub(r"\((sic)[!.]\)",r"(\1)",t,flags=re.I)
    t=re.sub(r"\b(I{1,3}) (MEF|MAF)\b",lambda m:{"I":"One","II":"Two","III":"Three"}[m[1]]+" "+m[2],t); t=re.sub(r"\bMG (?=[A-Z][a-z])","Major General ",t); t=re.sub(r"\bDep (?=SecDef|SecState|Amb)","Deputy ",t); t=re.sub(r"\bCategory ([A-F])\b",r"Category @\1@",t)
    t=re.sub(r"\b(C|F|B|A|T|O|AC|KC|EC|RB|UH|CH|AH|EB)(?=(?:4|5|28|47|52|57|100|101|102|105|111|118|121|123|124|130|135|141)[A-H]?\b)",r"\1-",t); t=re.sub(r"\bM(?=(?:14|16|48|60|79|113)(?:A\d|'?s)?\b)","M-",t); t=re.sub(r"\b([Rr]ef)(?:erence)? ([A-F])\b(?!\.[A-Z])",lambda m:("Reference" if m[1][0]=="R" else "reference")+f" @{m[2]}@",t)
    t=items(half(t)); t=t.replace("“",'"').replace("”",'"').replace("‘","'").replace("’","'").replace("*",""); t=pre(t)
    t=re.sub(r"\bi\.e\.,?","that is,",t); t=re.sub(r"\be\.g\.,?","for example,",t); t=re.sub(r"\betc\.(?=\s+[A-Z]|[\"')\]]*\s*$)","et cetera.",t); t=re.sub(r"\betc\.","et cetera",t)
    t=re.sub(r"\b((?:[A-Z]\.){3,})("+OPEN+")?",lambda m:(m[1].replace(".","")+("." if m[2] is not None else "")) if m[1].replace(".","") in ACR else m[1],t)
    t=re.sub(r"U\.S\."+OPEN,"US.",t); t=t.replace("U.S.","US")
    t=re.sub(r"(@[AP]@ @M@)\.?"+OPEN.replace("(?:If|","(?:Reference|Following|Subject|Drafted|Secret|Confidential|Top|Received|Repeated|Literally|If|"),r"\1.",t)                                                                    # "... at 8 p.m. The ..." is a sentence end, "8 p.m. Washington time" is not
    t=re.sub(r"(@[AP]@ @M@) ([A-Z][a-z]+)(?= [a-z]|,)",noon,t)
    t=re.sub(r"\bJr\."+OPEN,"Junior.",t); t=re.sub(rf"\bJr\.(?= (?:{MON})\b)","Junior.",t); t=re.sub(r"\bJr\.","Junior",t)
    t=re.sub(r"\bLOC's\b","LOCs",t); t=re.sub(r"\bB-52's?\b","B fifty-twos",t); t=t.replace("SA-2","SA two")
    t=re.sub(r"Hanoi\s*/\s*Haiphong","Hanoi Haiphong",t); t=t.replace("and/or","and or"); t=re.sub(r"\b2/3\b","two thirds",t); t=t.replace("4/14/66","April fourteenth, sixty-six").replace("Viet Cong/Hanoi","Viet Cong and Hanoi")
    t=re.sub(r"(?<![\w/.])([A-Za-z][A-Za-z.]+)/([A-Za-z][A-Za-z.]+)/([A-Za-z][A-Za-z]+)(?![\w/])",r"\1, \2 and \3",t)       # land/sea/air: "land, sea and air"
    t=re.sub(r"(?<=[A-Za-z\ue002])\s*/\s*(?=[A-Z\ue001])"," and ",t); t=re.sub(r"(?<=[A-Za-z])\s*/\s*(?=[a-z])" if SLASH!=" " else r"(?<=[a-z])\s*/\s*(?=[a-z])",SLASH,t)
    clauses=re.search(r"; (?:and |or )?\(\d{1,2}\) [a-z]",t)                                                        # "(1) French forces would not ...; (2) France would not ...; (3) the armies ...": one sentence, though two of its items begin with a name
    t=re.sub(r"(?<=; )\((\d{1,2})\)\s*(?=[\"']?[A-Z])",lambda m:card(m[1])+", ",t); t=re.sub(r"(?<=: )\(1\)\s*(?=[\"']?[A-Z][^.?!]*;(?: and)? (?:two, |\(2\)))","one, ",t)             # "...; (5) Paris should urge": no sentence of its own
    t=re.sub(r"(?:(?<=^)|(?<=^\")|(?<=[.?!:;] )|(?<=[.?!][\"'] ))\((\d{1,2})\)\s*(?=[\"']?(?:[A-Z]|\d))",lambda m:card(m[1])+", " if clauses and m.start()>1 and m.string[m.start()-2] in ":;" else card(m[1]).capitalize()+". ",t); t=re.sub(r"\((\d{1,2})\)\s*",lambda m:card(m[1])+", ",t); t=re.sub(r"\(([a-hA-H])\)\s*",lambda m:f"@{m[1].upper()}@, ",t); t=re.sub(r"^([\"']?)([a-hj-z])\. ",lambda m:f"{m[1]}@{m[2].upper()}@. ",t); t=re.sub(r"^I\. ","One. ",t)
    t=re.sub(r"\bOption ([ABC])\b|\boption ([ABC])\b",lambda m:f"Option @{(m[1] or m[2])}@",t); t=re.sub(r"\b(Course|Alternative) ([ABC])\b",r"\1 @\2@",t); t=t.replace('for "A"','for @A@').replace("subheading \"b\"","subheading @B@").replace("A, B-O, B-P, and C","@A@, B-O, B-P, and @C@")
    t=re.sub(r"\$(\d+)\.(\d+) (million|billion)",lambda m:f"{card(m[1])} point {' '.join(card(c) for c in m[2])} {m[3]} dollars",t)
    t=re.sub(r"(JCSM)[- ](\d+)-(\d+)",lambda m:f"JCSM {card(m[2])}, {card(m[3])}",t); t=t.replace("2-AR","two AR").replace("EMBTEL 4880","EMBTEL forty-eight eighty")
    t=re.sub(r"(\d+)-(\d+)\s*%",lambda m:f"{card(m[1])} to {card(m[2])} percent",t); t=re.sub(r"(\d+)\s*%",lambda m:card(m[1])+" percent",t)
    t=re.sub(r"\b(1[89]\d\d)-(\d\d)\b",lambda m:f"{year(m[1])} to {year(m[1][:2]+m[2])}",t)
    t=re.sub(rf"\b(\d{{1,2}})-(\d{{1,2}}) ({MON})\b",lambda m:f"{card(m[1])} {'and' if int(m[2])==int(m[1])+1 else 'to'} {card(m[2])} {m[3]}",t)
    t=re.sub(rf"\b({MON}) (\d{{1,2}}(?:, ?\d{{1,2}})*,? (?:and|or|to|through|until) \d{{1,2}})\b(?!,\d{{3}}|[:.]\d|-|/|%|\s*(?:@[AP]@|(?:{MON}|{UNITS})\b))",
        lambda m:m[0] if max(int(x) for x in re.findall(r"\d+",m[2]))>31 else m[1]+" "+re.sub(r"\d+",lambda k:nw(int(k[0]),to="ordinal"),m[2]),t)                                  # December 2 and 4; August 6, 15, 18 and 21
    t=re.sub(rf"\b({MON}) (\d{{1,2}}(?:, ?\d{{1,2}})+)(?=,? (?:and|or) (?:{MON}) \d)",lambda m:m[1]+" "+re.sub(r"\d+",lambda k:nw(int(k[0]),to="ordinal"),m[2]),t)
    t=re.sub(rf"({MON}) (\d{{1,2}})-(\d{{1,2}})\b",lambda m:f"{m[1]} {nw(int(m[2]),to='ordinal')} to {nw(int(m[3]),to='ordinal')}",t)
    t=re.sub(rf"\b(\d{{1,2}}) ({MON})\b",lambda m:f"{card(m[1])} {m[2]}",t)
    t=re.sub(rf"\b({MON}) (\d|[12]\d|3[01])(?!\d|,\d|st|nd|rd|th)\b",lambda m:f"{m[1]} {nw(int(m[2]),to='ordinal')}",t).replace("Feb.","February")
    t=re.sub(r"\b([1-9]\d\d)(st|nd|rd|th)\b(?! (?:meeting|session|day|anniversary|parallel|meridian|birthday|time|plenary|Meeting|Session|Congress|Council|council|NSC|ship))",lambda m:unit(int(m[1])),t)
    t=re.sub(r"\b(\d+)(st|nd|rd|th)\b",lambda m:nw(int(m[1]),to="ordinal").replace(" and "," "),t)
    t=re.sub(r"\b(50-50|60-40)\b",lambda m:" ".join(card(x) for x in m[0].split("-")),t)
    t=re.sub(r"\b(\d{1,3})-(\d{1,3})\b(?!-)",lambda m:f"{card(m[1])} to {card(m[2])}",t)
    t=re.sub(rf"\b(1[89]\d\d|17\d\d(?! (?:{UNITS})\b))\b",lambda m:year(m[1]),t)
    t=re.sub(r"\b([1-9]\d)00\b(?!,)",lambda m:card(m[1])+" hundred" if int(m[1])%10 else card(m[0]),t)
    t=re.sub(r"(?<=\d)\.(?=\d)"," point ",t); t=re.sub(r"\d{1,3}(?:,\d{3})+",lambda m:card(m[0].replace(",","")),t); t=re.sub(r"\d+",lambda m:card(m[0]),t); t=re.sub(r"(?<=[a-z])/(?=[a-z])"," slash ",t); t=re.sub(r"(?<=[a-z])/(?=[A-Z\ue001@])"," ",t)
    for p,r in WORDS: t=re.sub(r"(?<![A-Za-z])(?:"+p+r")(?![A-Za-z])",lambda m:stop(m,r),t)
    t=re.sub(r"(?<![A-Za-z@.\[/'-])("+ROM+r")(?![A-Za-z@]|['-]?[A-Z\d]|\.[A-Z\d])",lambda m:card(roman(m[1])) if len(m[1])>1 else m[0],t)                # "Ronning II", "Hickory II": any Roman number that is still there
    t=re.sub(r"(?<=[.?!] )(quote|unquote|repeat|representatives?|information|messages?|telegrams?|meetings?|paragraphs?|governments?|departments?|reference|top secret|regarding)\b",lambda m:m[1][0].upper()+m[1][1:],t)      # a word written out from an abbreviation begins a sentence too
    t=re.sub(r"\s*\[\s*\?\s*\]",",",t); t=re.sub(r"\s*\[([A-Za-z]{1,4}|Ball's position|April [^\]]*)\]",r" \1",t); t=re.sub(r"\s*\[([^\]]*)\]",r", \1,",t); t=re.sub(r"[\[\]]","",t)        # a bracket whose partner stands in another paragraph
    t=re.sub(r"\s*\.{3,}\s*-+\s*|\s*-{2,}\s*",", ",t); t=re.sub(r"\.{3,}([)\"'\]]*)\s*(?=[\"(\[]?\ue001?[A-Z])",lambda m:(")" if ")" in m[1] else "")+". ",t); t=re.sub(r"\s*\.{3,}\s*",", ",t)
    t=re.sub(r"\s+-\s+",", ",t)
    t=re.sub(r"@([A-Z])@'s\b",r"@\1s@",t)
    t=re.sub(r"(?<=[.?!])(\"?)\s+\(([^()]*[^().?!])\.?\)\.?(?=\s+[A-Z\"'(]|\s*$)",lambda m:f"{m[1]} {m[2][0].upper()+m[2][1:]}.",t)                       # a source in brackets after the sentence is a sentence of its own
    t=re.sub(r"\s*\(([^)]*)\)",r", \1,",t); t=t.replace("(","").replace(")",""); t=t.replace('"',""); t=re.sub(r"(?<!\w)'|'(?!\w)","",t)
    t=re.sub(r"\.?\s*\ue000",",",t)
    t=re.sub(r"^[\s,.\-]+","",t); t=re.sub(r"\s+([,.;:?!])",r"\1",t); t=re.sub(r",(\s*,)+",",",t); t=re.sub(r",\s*([.;:?!])",r"\1",t); t=re.sub(r"([.:;?])\s*,",r"\1",t); t=re.sub(r"\s+"," ",t).strip()
    t=re.sub(r"\.(?:\s*\.)+",".",t); t=re.sub(r"([?!])\s*\.",r"\1",t)
    if re.search(r"\b(?:and|or|but)$",t): t+=";"                        # an item of a list that ends in "and": the voice stays up
    if t: t=t[0].upper()+t[1:]
    t=opens(t); t=re.sub("\ue001([A-Z]+)\ue002(?:('?s)(?![a-z]))?",lambda m:f"[{m[1]}{m[2] or ''}](/{letters(m[1])}{'' if not m[2] else 'ᵻz' if m[1][-1] in 'SXZH' else 's' if m[1][-1]=='F' else 'z'}/)",t); t=KEYS.sub(link,t); t=bows(t) if not VIETNAM and "ow" in t else t; t=re.sub(r"@([A-Z])@",lambda m:f"[{m[1]}](/{L[m[1]]}/)",t)
    t=re.sub(r"@([A-Z])s@",lambda m:f"[{m[1]}'s](/{L[m[1]]}{'ᵻz' if m[1] in 'HSXZ' else 's' if m[1] in 'F' else 'z'}/)",t)
    return t
def plain(t): return re.sub(r"\[([^\]]+)\]\([^)]*\)",r"\1",t)
