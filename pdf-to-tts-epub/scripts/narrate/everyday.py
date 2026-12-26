"""everyday.py -- what ordinary books print and a voice stumbles over.

say.py was first written for government papers of the 1940s to 1960s. This part holds what other books need: pounds, shillings and pence, feet
and inches, "Prof.", "Geo.", "Baker St.", "vol. iii", "Chapter XLII", "he/she", "a14", "in 1492", dashes and dots as single signs. It runs
before every other rule and writes the short form out in words, so the later rules see plain English.

    everyday(text, other)     other = True in a book that is not on Vietnam (say.VIETNAM is False): a few rules that a military paper would not bear
    big(roman)                the value of a Roman numeral up to 399, or None ("MIX" and "CIVIL" are none)
"""
import re
from num2words import num2words as nw
def card(n): return nw(int(n)).replace(","," ").replace(" and "," ").replace("  "," ")
def ordinal(n): return nw(int(n),to="ordinal").replace(" and "," ")
CAP=r"[A-Z][A-Za-z'’]+"                                                                # a word with a capital
ONE=r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[a-z]+teen|(?:twen|thir|for|fif|six|seven|eigh|nine)ty(?:-[a-z]+)?|hundred|thousand|million|half|quarter|dozen|several|few|many)"
N=rf"(?:\d[\d,]*(?:\.\d+)?|{ONE})"
# what can only open a new sentence, so the full stop of the abbreviation before it is the end of the last one
OPENER=r"(?=\s+[\"“'‘(\[]?(?:The|This|That|These|Those|There|Then|Thus|He|She|It|They|We|You|I|In|On|At|As|And|But|If|For|From|By|To|Of|Or|Nor|No|Not|So|When|Where|While|What|Who|Why|How|His|Her|Its|Their|Our|My|Your|All|Each|Every|Some|Many|Most|Both|Such|Only|After|Before|Since|Until|Although|Though|Because|However|Moreover|Meanwhile|Perhaps|Yet|Now|Here|Once|One|Two|Another|Other|Under|With|Without|Upon|During|Soon|Again|Even|Never|Next|Nothing|Nobody|Let|Do|Did|Is|Was|Were|Are|Had|Has|Have|Can|Could|Will|Would|Shall|Should|May|Might|Must)\b)"
END=re.compile(OPENER+r"|(?=[\"”’]\s+[\"“‘(]?[A-Z])|\s*[\"”'’)\]]*\s*$")
def dot(m,x):
    """the written-out word, with a full stop when the abbreviation also ended the sentence"""
    return x+"." if m[0].rstrip().endswith(".") and END.match(m.string,m.end()) else x+(" " if m[0].endswith(" ") else "")

# ---- signs
FRAC={"½":"1/2","¼":"1/4","¾":"3/4","⅓":"1/3","⅔":"2/3","⅛":"1/8","⅜":"3/8","⅝":"5/8","⅞":"7/8","⅕":"1/5","⅖":"2/5","⅗":"3/5","⅘":"4/5","⅙":"1/6","⅚":"5/6"}
PARTS={2:("half","halves"),4:("quarter","quarters")}
def part(a,b):
    a,b=int(a),int(b); one,more=PARTS.get(b,(ordinal(b),ordinal(b)+"s")) if b not in (100,1000) else (ordinal(b)[4:],ordinal(b)[4:]+"s"); return f"{card(a)} {one if a==1 else more}"
def signs(t):
    t=re.sub(r"(?<=\d)[-\u2013\u2011](?=[½¼¾])","",t); t=re.sub(r"(?<=\d) ?(k|c|m)?m(?:²|\^2\b)",lambda m:" square "+{"k":"kilometers","c":"centimeters","m":"millimeters"}.get(m[1],"meters"),t); t=re.sub(r"(?<=\d) ?(ft|in|mi|yd)\.?(?:²|\^2\b)",lambda m:" square "+{"ft":"feet","in":"inches","mi":"miles","yd":"yards"}[m[1]],t)
    t=re.sub(r"[\u00a0\u2002-\u200a\u202f]"," ",t); t=re.sub(r"[\u200b\u2060\ufeff\u00ad]","",t); t=re.sub(r"[\u2010\u2011\u2043]","-",t)
    t=re.sub(r"(?<=[\w)])\s*[\u2013\u2212]\s*(?=\d)|(?<=\d)\u2013(?=[\dA-Z])","-",t)                    # 1914–18, pp. 12–15
    t=re.sub(r"(?:(?<=^)|(?<=[\s(]))[-\u2212\u2013](?=\d+(?:\.\d+)? ?(?:°|degrees?\b|%|per ?cent))","minus ",t)
    t=re.sub(r"(?<=\w)[\u2014\u2015]([\"”])(?=\s+[\"“(]?[A-Z]|\s*$)",r".\1",t)                                                                          # “I have—” He stopped.
    t=re.sub(r"\s*[\u2014\u2015]\s*|\s+\u2013\s+|(?<=[A-Za-z,;])\u2013(?=[A-Za-z])"," -- ",t); t=re.sub(r"\s*\u2026\s*(?=[.?!,;:\"”'’)])","",t); t=re.sub(r"\s*\u2026\s*"," ... ",t)
    for k in FRAC:
        if k in t and k not in "½¼": a,b=FRAC[k].split("/"); t=re.sub(rf"(?<=\d) ?{k}"," and "+part(a,b),t).replace(k,part(a,b))
    t=re.sub(rf"({N}) ?[×✕] ?({N})(?= ?(?:feet|foot|ft|inch(?:es)?|in\.|yards?|yds?|met(?:er|re)s?|m\b|cm|mm|miles?))",r"\1 by \2",t); t=re.sub(r"(?<=\d) ?[×✕] ?(?=\d)"," times ",t); t=re.sub(r"(?<=\d) ?÷ ?(?=\d)"," divided by ",t)
    t=re.sub(r"\s*°\s?F\b(?!\.[A-Z])\.?",lambda m:dot(m," degrees Fahrenheit"),t); t=re.sub(r"(?<=\d)\s*°\s?C\b(?!\.[A-Z])\.?",lambda m:dot(m," degrees Celsius"),t)
    t=re.sub(r"§§ ?(?=\d)","sections ",t); t=re.sub(r"§ ?(?=\d)","section ",t); t=re.sub(r"¶ ?(?=\d)","paragraph ",t); t=re.sub(r"^[•▪‣◦·] *","",t)
    t=re.sub(r"\s*&c\b\.?",lambda m:dot(m," et cetera") if m[0].endswith(".") else " et cetera",t)                                     # "coal, iron, &c."
    t=re.sub(r"(?<=[A-Za-z])[\u2e3a\u2e3b]","",t); t=re.sub(r"[\u2e3a\u2e3b](?=[a-z])","blank",t); t=re.sub(r"[\u2e3a\u2e3b]","Blank",t)                   # Commodore J⸺, the ⸺shire regiment, General ⸺'s order
    t=re.sub(r"\s*(?:\^2\b|²)"," squared",t); t=re.sub(r"\s*(?:\^3\b|³)"," cubed",t); t=re.sub(r"\s*\^\s*(?=[\dn-])"," to the power ",t); t=re.sub(r"\s+[×✕]\s+"," times ",t)
    for a,b in SIGNS: t=t.replace(a,b) if a in t else t
    if "__" in t: t=blanks(t)
    t=re.sub(r"(?<![\w+/)])\+ ?(?=\d)","plus ",t)
    t=re.sub(r"(?<=\d) ?< ?(?=\d)"," less than ",t); t=re.sub(r"(?<=\d) ?> ?(?=\d)"," more than ",t); t=re.sub(r"_{2,}|(?<!\w)_|_(?!\w)","",t)
    return re.sub(r"[©®™†‡]","",t)
def blanks(t):                                                                                                                                     # what a form leaves open: "not to exceed $______", "______, 19__", "Mr. J____", "of ____shire"
    t=re.sub(r"\$ ?_{2,}","blank dollars",t); t=re.sub(r"(?<=\b1[5-9])_{2,}|(?<=\b20)_{2,}"," blank",t); t=re.sub(r"(?<=[A-Za-z])_{2,}(?![A-Za-z])","",t); t=re.sub(r"(?<![\w*])_{3,}(?=[a-z])","blank",t)
    return re.sub(r"(?<![\w*])_{3,}(?![\w*])","blank",t) if re.search(r"[A-Za-z]{2}",t) else t
POSTAL=dict(x.split(":") for x in """AL:Alabama AK:Alaska AZ:Arizona AR:Arkansas CA:California CO:Colorado CT:Connecticut DE:Delaware FL:Florida GA:Georgia HI:Hawaii ID:Idaho IL:Illinois IN:Indiana IA:Iowa KS:Kansas KY:Kentucky LA:Louisiana ME:Maine MD:Maryland MA:Massachusetts
MI:Michigan MN:Minnesota MS:Mississippi MO:Missouri MT:Montana NE:Nebraska NV:Nevada NH:New_Hampshire NJ:New_Jersey NM:New_Mexico NY:New_York NC:North_Carolina ND:North_Dakota OH:Ohio OK:Oklahoma OR:Oregon PA:Pennsylvania RI:Rhode_Island SC:South_Carolina SD:South_Dakota
TN:Tennessee TX:Texas UT:Utah VT:Vermont VA:Virginia WA:Washington WV:West_Virginia WI:Wisconsin WY:Wyoming""".split())
ZIP=re.compile(r"\b(D\. ?C\.?|DC|"+"|".join(sorted({v.replace("_"," ") for v in POSTAL.values()},key=len,reverse=True))+"|"+r"(?<=[a-z], )(?:"+"|".join(POSTAL)+r")|Mass\.|Conn\.|Calif\.|Cal\.|Penna\.|Pa\.|Va\.|Md\.|Ga\.|Fla\.|Ill\.|Mich\.|Wis\.|Tex\.|Tenn\.|Wash\.|Colo\.|N\. ?[YJCHM]\.),? (\d{5})(?:-(\d{4}))?\b(?! [a-z]|[,.]\d)")
def zips(t):                                                                                                                                        # "Cambridge, MA 02138": the state by its name, the code by its figures
    d=lambda n:" ".join("oh" if c=="0" else card(c) for c in n)
    return ZIP.sub(lambda m:POSTAL.get(m[1],m[1]).replace("_"," ")+" "+d(m[2])+(", "+d(m[3]) if m[3] else ""),t)
SIGNS=[("√","the square root of "),("≈"," about "),("≠"," does not equal "),("≤"," at most "),("≥"," at least "),("∞","infinity"),("µ","micro"),(" > "," is greater than "),(" < "," is less than "),("→"," to "),("‰"," per thousand")]
GREEK=dict(zip("αβγδεζηθικλμνξοπρστυφχψωΔΣΩΦΨΠΛΘ","alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon phi chi psi omega delta sigma omega phi psi pi lambda theta".split()))
STRANGE=re.compile(r"(?:[\u0370-\u03ff\u1f00-\u1fff\u0400-\u052f\u0590-\u05ff\u0600-\u06ff\u0900-\u0dff\u0e00-\u0e7f\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]+[ ,;·-]*)+")
LOST=[]                                                                                          # words in letters the voice cannot read: left out, and reported by make_script.py
def alien(t):
    t=re.sub(r"(?<![\u0370-\u03ff\u1f00-\u1fff])["+"".join(GREEK)+r"](?![\u0370-\u03ff\u1f00-\u1fff])",lambda m:GREEK[m[0]],t)
    def f(m): LOST.append(m[0].strip()); return " "
    return STRANGE.sub(f,t)

# ---- money
PENCE="0 one two three four five six seven eight nine ten eleven".split()
def pence(n): n=int(n); return "one penny" if n==1 else PENCE[n]+"pence" if 1<n<12 else card(n)+" pence"
NOTE=r"(?= (?:notes?|bills?|loans?|prize|reward|fine|fee|bond|cheque|check|shares?|coins?|piece)\b)"
def money(t,sterling=False):
    D=r"\d+(?:,\d{3})*"; M=r"(?: (?:million|billion|thousand|m|bn)\b)?"
    def big_(x): return x.replace(" bn"," billion").replace(" m"," million") if re.search(r" (?:m|bn)$",x) else x
    def pounds(m):                                                                      # £4 10s. 6d.
        n=m[1]; out=f"{n} pound"+("" if n=="1" else "s")
        if m[2]: out+=f", {m[2]} shilling"+("" if m[2]=="1" else "s")
        if m[3]: out+=" and "+pence(m[3])
        return dot(m,out)
    t=re.sub(rf"£ ?({D}),? (\d{{1,2}})s\b\.?(?:,? (\d{{1,2}}) ?d\b\.?)?",pounds,t)
    t=re.sub(rf"£ ?({D}(?:\.\d+)?{M}){NOTE}",lambda m:big_(m[1])+" pound",t)
    t=re.sub(rf"£ ?({D})\.(\d\d)(?![\d.])(?! (?:million|billion|thousand|m|bn)\b)",lambda m:f"{m[1]} pound{'' if m[1]=='1' else 's'} {m[2]}",t)
    t=re.sub(rf"£ ?({D}(?:\.\d+)?)(?:-|–| to )£? ?({D}(?:\.\d+)?{M})",lambda m:f"{m[1]} to {big_(m[2])} pounds",t)
    t=re.sub(rf"£ ?({D}(?:\.\d+)?{M})",lambda m:"1 pound" if m[1]=="1" else big_(m[1])+" pounds",t)
    t=re.sub(rf"€ ?({D}(?:\.\d+)?{M})|({D}(?:\.\d+)?{M}) ?€",lambda m:big_(m[1] or m[2])+" euros",t); t=re.sub(rf"¥ ?({D}(?:\.\d+)?{M})",lambda m:big_(m[1])+" yen",t)
    t=re.sub(r"\b1 ?¢","one cent",t); t=re.sub(r"(?<=\d) ?¢"," cents",t)
    t=re.sub(r"\b(\d{1,2})s\.? (\d{1,2}) ?d\b\.?",lambda m:dot(m,f"{card(m[1])} shilling{'' if m[1]=='1' else 's'} and {pence(m[2])}"),t)       # 7s. 6d.
    if sterling:                                                                                                                                       # only where the book counts in shillings: elsewhere "6d" is an item
        t=re.sub(r"(?<![\w.,$£/-])(\d{1,2})s\.(?!\w)",lambda m:dot(m,f"{card(m[1])} shilling{'' if m[1]=='1' else 's'}"),t); t=re.sub(r"(?<![\w.,$£/-])(\d{1,2})s\b(?=,? (?:a|per|each|for)\b)",lambda m:f"{card(m[1])} shillings",t)
        t=re.sub(r"(?<![\w.,$£/-])(\d{1,2}) ?d\.(?!\w)",lambda m:m[0] if m[1][-1] in "23" and (not t[:m.start()].strip() or re.match(r" [A-Z]",t[m.end():]) or re.search(r"(?:the|and|[;:.]) $",t[:m.start()])) else dot(m,pence(m[1])),t)      # "2d. The tenure of office" is the second point
    return t

# ---- measures: only behind a number
UNIT={"ft":("foot","feet"),"in":("inch","inches"),"yd":("yard","yards"),"yds":("yard","yards"),"mi":("mile","miles"),"lb":("pound","pounds"),"lbs":("pound","pounds"),"oz":("ounce","ounces"),"cwt":("hundredweight","hundredweight"),"gal":("gallon","gallons"),"gals":("gallon","gallons"),"qt":("quart","quarts"),"qts":("quart","quarts"),"bu":("bushel","bushels"),
 "hr":("hour","hours"),"hrs":("hour","hours"),"min":("minute","minutes"),"mins":("minute","minutes"),"sec":("second","seconds"),"secs":("second","seconds"),"yr":("year","years"),"yrs":("year","years"),"wk":("week","weeks"),"wks":("week","weeks"),"mo":("month","months"),"mos":("month","months"),
 "kg":("kilogram","kilograms"),"mg":("milligram","milligrams"),"cm":("centimeter","centimeters"),"ml":("milliliter","milliliters"),"hp":("horsepower","horsepower"),"mph":("mile an hour","miles an hour"),"m.p.h":("mile an hour","miles an hour"),"kph":("kilometer an hour","kilometers an hour"),"rpm":("revolution a minute","revolutions a minute"),"r.p.m":("revolution a minute","revolutions a minute"),
 "Hz":("hertz","hertz"),"kHz":("kilohertz","kilohertz"),"MHz":("megahertz","megahertz"),"GHz":("gigahertz","gigahertz"),"KB":("kilobyte","kilobytes"),"MB":("megabyte","megabytes"),"GB":("gigabyte","gigabytes"),"TB":("terabyte","terabytes"),"kW":("kilowatt","kilowatts"),"MW":("megawatt","megawatts"),"psi":("pound per square inch","pounds per square inch")}
NEEDS={"in","mi","min","sec","mo","bu","gal","gals","yr","wk"}                                                                               # "5 in" may be "5 in all", "2 min" is seldom printed: these want their full stop
METRIC={"m":("meter","meters"),"g":("gram","grams"),"l":("liter","liters"),"V":("volt","volts"),"W":("watt","watts")}
U="|".join(re.escape(k) for k in sorted(UNIT,key=len,reverse=True))
def one(n): return n.lower() in ("1","one")
AFTER=set("a an the of in and or to for by from per with at on as but is are was were be been has have had will would can could may might must each every long wide high deep tall thick broad away apart above below across square more less later after before behind beyond into out over under up down off along around between within than then that this these those which who when where while if it its he she they we his her their our long-range or-so ahead back below downstream upstream north south east west northeast northwest southeast southwest inland offshore high-water nearer short clear through toward towards until till since so not all only about downward upward worth net gross".split())
KIND={"ft","in","yd","mi","lb","oz","gal","cwt","hr","min","sec","kg","cm"}
def measures(t,other=False):
    t=re.sub(r"(?<=\w)[-\u2010](ft|in|lb|yd|mi|oz|hr|min|sec|gal)\b\.?(?= [a-z])",lambda m:"-"+UNIT[m[1]][0] if re.search(rf"(?:\d|\b{ONE})$",t[:m.start()]) else m[0],t)       # a 10-ft. pole, a six-in. gun
    def f(m):
        n,sq,u,d=m[1],m[2],m[3],m[4]
        if u in NEEDS and not d or u in ("sec","secs") and re.match(r"\.? ?(?:\d|[IVXLivxl]+\b)",m.string[m.end(3):]): return m[0]                              # "Article 3, sec. I"
        nxt=re.match(r" ([a-z]+(?:-[a-z]+)*)\b",m.string[m.end():]); kind=u in KIND and nxt and nxt[1] not in AFTER and not re.fullmatch(ONE,nxt[1]) and not nxt[1].endswith("ly")               # "500 lb. bombs" weigh 500 pounds, but are 500-pound bombs
        w=UNIT[u][0 if one(n) and not sq or kind else 1]; s={"sq":"square ","cu":"cubic "}.get((sq or "").strip(" ."),"")
        x=f"{n} {s}{w}"; return x if kind else x+"." if d and END.match(m.string,m.end()) and not re.match(r"\s+(?:in|of|by|and|or|to|at|a|the|for)\b",m.string[m.end():]) else x
    for _ in "12": t=re.sub(rf"(?<![\w$£/])({N})\s?(sq\.? |cu\.? )?({U})\b(?!['’/]|-\w)(\.(?![A-Za-z]))?",f,t)
    if other: t=re.sub(r"(?<=\d) ?mm\b\.?(?= (?:of|in|long|wide|thick|deep|high|per|and|or|to|by|from|apart)\b|[,;:)]|\.?\s*$)"," millimeters",t)
    if other: t=re.sub(rf"(?<![\w$£€/.:-])(?<![$£€] )(\d[\d,]*(?:\.\d+)?) ?(m|g|l|V|W)\b(?!\.\s+[A-Z(]|[.'’/&-]\w|\w)",lambda m:m[0] if re.search(r"(?i)(?:graphs?|paras?\.?|sections?|items?|notes?|pages?|p\.|articles?|annex|tab|room|figs?\.|figures?|tables?|chapters?) $",t[:m.start()]) else f"{m[1]} {METRIC[m[2]][0 if one(m[1]) else 1]}",t)
    return re.sub(rf"\b({N}) (?:sq|cu)\. (?=(?:feet|foot|inches|yards|miles|meters|metres|kilometers)\b)",lambda m:f"{m[1]} {'square' if 'sq' in m[0] else 'cubic'} ",t)

# ---- people and places
GEN={"lieut":"Lieutenant","lt":"Lieutenant","maj":"Major","brig":"Brigadier","adj":"Adjutant","adjt":"Adjutant","col":"Colonel","insp":"Inspector","surg":"Surgeon","q.m":"Quartermaster","atty":"Attorney","dep":"Deputy","vice":"Vice","rear":"Rear","asst":"Assistant"}
RANK={"Lieut":"Lieutenant","Sergt":"Sergeant","Sgt":"Sergeant","Corpl":"Corporal","Cpl":"Corporal","Pvt":"Private","Pfc":"Private First Class","Comdr":"Commander","Cmdr":"Commander","Cdr":"Commander","Supt":"Superintendent","Insp":"Inspector","Prof":"Professor","Profs":"Professors","Rev":"Reverend","Revd":"Reverend","Mlle":"Mademoiselle","Mlles":"Mesdemoiselles","Atty":"Attorney","Treas":"Treasurer","Adjt":"Adjutant","Bp":"Bishop","Abp":"Archbishop"}
FIRST={"Geo":"George","Wm":"William","Thos":"Thomas","Chas":"Charles","Jas":"James","Jno":"John","Robt":"Robert","Benj":"Benjamin","Saml":"Samuel","Danl":"Daniel","Edw":"Edward","Edwd":"Edward","Jos":"Joseph","Alex":"Alexander","Fredk":"Frederick","Nathl":"Nathaniel","Richd":"Richard","Archd":"Archibald","Theo":"Theodore","Eliz":"Elizabeth","Margt":"Margaret"}
STATES={"VA":"Virginia","PA":"Pennsylvania","GA":"Georgia","MD":"Maryland","TENN":"Tennessee","MISS":"Mississippi","ALA":"Alabama","KY":"Kentucky","TEX":"Texas","ARK":"Arkansas","ILL":"Illinois","IND":"Indiana","MASS":"Massachusetts","CONN":"Connecticut","MICH":"Michigan","WIS":"Wisconsin","FLA":"Florida","MO":"Missouri","CAL":"California","CALIF":"California","COL":"Colorado","COLO":"Colorado","DEL":"Delaware","VT":"Vermont","LA":"Louisiana","WASH":"Washington"}
def people(t):
    def gen(m):                                                                                                                                         # Brig.-Gen., MAJ.-GEN., Lieut.-Col., Adjt.-Gen.
        a=GEN.get(m[1].lower().rstrip(".")); b={"gen":"General","col":"Colonel","adm":"Admiral","com":"Commander"}[m[2].lower()[:3]]
        return dot(m,f"{a} {b}") if a else m[0]
    t=re.sub(r"\bWg\.? ?(?:Cdr|Comdr|Cmdr)\b\.?","Wing Commander",t)
    t=re.sub(r"\b([A-Za-z]{2,6}|Q\.M)\.?[-\u2010] ?(Gen(?:['’]l|eral)?|GEN(?:['’]L|ERAL)?|Col(?:onel)?|COL(?:ONEL)?|Adm(?:iral)?|ADM(?:IRAL)?|Comdr)\b\.?",gen,t); t=re.sub(r"\b(Asst|ASST)\.? (?=Adj|Sec|Surg|Atty|Supt|Prof|Insp)","Assistant ",t)
    for d in (RANK,FIRST):
        for k in d:
            if k in t or k.upper() in t: t=re.sub(rf"\b(?:{k}|{k.upper()})\.(?= (?:[A-Z]\.|{CAP}))",d[k],t)
    t=re.sub(r"\b((?:the|The) )(Rev|Prof|Supt|Sergt|Sgt)\. ",lambda m:m[1]+RANK[m[2]]+" ",t)
    t=re.sub(r"(?<=\w),? Esq\b\.?",lambda m:dot(m,", Esquire"),t); t=re.sub(rf"((?:{CAP}|[A-Z]\.),?) Sr\b\.?",lambda m:dot(m,m[1]+" Senior"),t)
    t=re.sub(r"(?<=, )([A-Z]{2,5})\.(?=,| \w|$|\"|”|\))",lambda m:dot(m,STATES[m[1]]) if m[1] in STATES and re.search(r"[A-Z]{2}[A-Z'’ -]*, $",t[:m.start()]) else m[0],t)               # "NEAR HAWES' SHOP, VA., May 30"
    t=re.sub(rf"(?<=[a-z] )(Co)\.(?=,? (?:{'|'.join(k.capitalize() for k in STATES)})\b\.)","County",t)                                            # Loudoun Co., Va.
    t=re.sub(r"(?:&|\band) Co\b(?!-)\.?",lambda m:dot(m,"and Company"),t); t=re.sub(rf"((?:{CAP}|[A-Z]\.|Bros\.) )Co\.",lambda m:m[1]+dot(m,"Company"),t)
    t=re.sub(r"\bCo\. (?=([A-L])\b(?![.']))",r"Company ",t); t=re.sub(r"\bCos\.(?= |,|$)","Companies",t); t=re.sub(r"\bBros\b\.?",lambda m:dot(m,"Brothers"),t); t=re.sub(r"(?<=[A-Za-z.],) Ltd\b\.?|(?<=[A-Za-z.]) Ltd\b\.?",lambda m:dot(m," Limited"),t)
    return t
WAY={"St":"Street","Ave":"Avenue","Av":"Avenue","Blvd":"Boulevard","Rd":"Road","Sq":"Square","Pkwy":"Parkway","Hwy":"Highway"}
NOWAY="Old|New|The|And|In|Of|At|By|From|To|For|With|When|After|Before|But|Then|Mount|Fort|Port|Sir|Lady|Lord|Saint|Mr|Mrs|Dr"
def places(t,other=False):
    def f(m):
        nxt=m.string[m.end():]
        if re.match(rf"\s+(?:{CAP}|[A-Z]\.)",nxt) and not re.match(OPENER,nxt): return m[0]                                                    # "Old St. Paul's", "Port St. Joe": a saint
        return m[1]+(WAY[m[2]]+("." if END.match(m.string,m.end()) and not nxt.lstrip().startswith(",") else ""))
    t=re.sub(rf"((?:\b(?!(?:{NOWAY})\b){CAP}|\d(?:st|nd|rd|th)) )({'|'.join(WAY)})\.",f,t)
    if other: t=re.sub(r"\b(Ky|Tenn|Conn|Fla|Penna?)\. (?=[A-Za-z])",lambda m:{"Ky":"Kentucky","Tenn":"Tennessee","Conn":"Connecticut","Fla":"Florida"}.get(m[1],"Pennsylvania")+" ",t)       # Ky. Derby (no marshal of that name here)
    return re.sub(rf"\bMt\. (?={CAP})","Mount ",t)

# ---- old printing
JOIN=[(r"\bD\. C\.(?=,|;|\)|\s*$|\s+[\da-z(])","D.C."),(r"(?<=ashington, )D\. C\.|(?<=ASHINGTON, )D\. C\.","D.C."),(r"\bU\. S\. A\.","U.S.A."),(r"\bU\. S\.(?! (?:Grant|GRANT))","U.S."),(r"\bN\. Y\.","N.Y."),(r"\bN\. J\.(?= [a-z]|,|;|$)","N.J."),(r"(?<=\d )([AaPp])\. ([Mm])\.",r"\1.\2."),(r"\bB\. C\.(?! [A-Z][a-z])","B.C."),(r"\bA\. D\.(?= \d)","A.D."),(r"\bPh\. D\b","Ph.D"),(r"\bi\. e\.","i.e."),(r"\be\. g\.","e.g."),(r"\bR\. ?R\.(?=,| [a-z]|$)","Railroad"),(r"\b[Pp]er [Cc]ent\.(?= [a-z(])","percent"),
 (r"(?<!\w)['‘’][Tt] (?=(?:is|was|were|will|would)\b)","'t"),(r"\b([Tt])he Hon\.",r"\1he Honorable")]
CLIP={"Sam'l":"Samuel","Dan'l":"Daniel","Nath'l":"Nathaniel","Gen'l":"General","Sec'y":"Secretary","Dep't":"Department","Int'l":"International","Nat'l":"National","Ass'n":"Association","Com'd'g":"Commanding","Comd'g":"Commanding","Rec'd":"Received","rec'd":"received","ob't":"obedient","Ob't":"Obedient","serv't":"servant","se'v't":"servant","Y'rs":"Yours","y'rs":"yours","Pres't":"President","Reg't":"Regiment","Lieut":"Lieutenant"}
CLIPPED=re.compile("(?<![\\w'])("+"|".join(re.escape(k).replace("'","['’]") for k in sorted(CLIP,key=len,reverse=True))+")(?![\\w'’])\\.?")
def old(t,other):
    for a,b in JOIN: t=re.sub(a,b,t)
    if "'" in t or "’" in t: t=CLIPPED.sub(lambda m:dot(m,CLIP[m[1].replace("’","'")]) if "'" in m[1].replace("’","'") else m[0],t)
    if other:
        t=re.sub(r"(?<![\w.])([A-Z])\. (?=[a-z]{3,})(?!(?:and|but|or|the|with|for|from|was|were|who|which|that)\b)",r"@\1@ ",t)                               # "F. fusca", "T. pratense": no full stop inside a name
        t=re.sub(r"\b([A-Z][a-z]{1,4}|[a-z]{2,4})\.(?= (?:[a-z]{3,}|de|di|du|et|of|in)\b)",lambda m:m[1] if m[1].lower() in ABBREV else m[0],t)                         # "Anat. of Vertebrates": the stop belongs to the abbreviation
    return t
ABBREV=set("anat nat mag hist bot zool geol phil proc trans soc acad roy bull journ rev chron comm obt svt lat gr fr ger eng dut dan sw heb crim con pub libr col univ inst dept assn ed eds repr abr illus pseud attrib approx est max avg misc supp suppl ser bibl med mus sci agr am brit surg theol math phys chem tom sup inf intro transl trad ital span port russ".split())
# ---- numbers in Roman
VAL={"I":1,"V":5,"X":10,"L":50,"C":100}
RX=re.compile(r"(?=[IVXLC])C{0,3}(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})$")
def big(r):
    r=r.upper()
    if not r or not RX.match(r): return None
    v=[VAL[c] for c in r]; return sum(-a if i+1<len(v) and a<v[i+1] else a for i,a in enumerate(v))
WHERE="[Ss]ecs?\\.|[Ss]ects?\\.|Chapters?|CHAPTERS?|chapters?|Chaps?\\.|chaps?\\.|CHAP\\.|Books?|BOOK|books?|Parts?|PART|Cantos?|CANTO|Psalms?|PSALM|Sonnets?|SONNET|Letters?|LETTER|Volumes?|VOLUME|volumes?|Vols?\\.|vols?\\.|VOL\\.|Sections?|SECTION|Acts?|ACT|act|Scenes?|SCENE|scene|Articles?|ARTICLE|Lectures?|LECTURE|Essays?|ESSAY|Plates?|PLATE|Figs?\\.|figs?\\.|Pages?|pages?|pp?\\.|Tables?|TABLE|Appendix|APPENDIX|Stave|STAVE|Bowl|Olympiad|Title|TITLE|Amendment|Nos?\\.|No\\.|canto|psalm|stanza|verse"
LONG={"sec.":"section","secs.":"sections","sect.":"section","sects.":"sections","chap.":"chapter","chaps.":"chapters","vol.":"volume","vols.":"volumes","fig.":"figure","figs.":"figures","p.":"page","pp.":"pages","no.":"number","nos.":"numbers"}
SAYS=re.compile(r"(?:Articles?|Chapters?|Titles?|Volumes?|Appendix|Sections?|Parts?|Books?|Acts?|Figures?|Tables?) (?=[IVX, andto-]+$)")                             # with these say.py knows the numbers up to 39 itself, and what follows them ("Article II (4)")
def romans(t):
    def f(m):
        a,s=m[1],m[2]
        if SAYS.match(m[0]) and all((big(x) or 0)<40 for x in re.findall("[IVX]+",s)) or s=="I" and a.lower().startswith("sect"): return m[0]              # "... against the sects. I felt ..."
        if a.lower().rstrip(".") in ("act","part","letter","letters","title","page","pages","no","verse") and s in ("I","i","c","C","l","L"): return m[0]              # "Act I", "part I play": say.py knows the first, the second is a pronoun
        if s in ("C","L","c","l") and not re.match("(?i)chap|psalm|canto|sonnet",a): return m[0]                                                          # "TABLE C" is a letter
        P=re.split(r"-|, | and | to ",s); V=[big(x) for x in P]
        if None in V or len(P)>1 and any(x in ("C","L","c","l") for x in P): return m[0]
        w=LONG.get(a.lower(),a); w=w.capitalize() if a[0].isupper() and w!=a else w; it=iter(V)
        return w+" "+re.sub(r"[IVXLCivxlc]+",lambda k:card(next(it)),re.sub("-"," to ",s))
    t=re.sub(rf"(?<![\w-])({WHERE}) ([IVXLC]+(?:(?:-|, | and | to )[IVXLC]+)*|[ivxlc]+(?:(?:-|, | and | to )[ivxlc]+)*)(?![\w'’]|\.\w|-[A-Za-z])",f,t)
    return t
KINGS="Charles|James|William|Edward|Richard|Henry|Louis|George|Philip|Frederick|Alexander|Napoleon|Elizabeth|Catherine|Peter|Nicholas|Ferdinand|Alfonso|Alphonso|Gustavus|Julius|Pius|Leo|Clement|Gregory|Innocent|Urban|Boniface|John|Paul|Benedict|Sixtus|Victor|Humbert|Umberto|Otto|Rudolf|Rudolph|Maximilian|Francis|Joseph|Christian|Ramses|Rameses|Ptolemy|Darius|Xerxes|Artaxerxes|Robert|David|Malcolm|Leopold|Albert|Baldwin|Constantine|Wilhelm|Friedrich|Karl|Ludwig|Ivan|Selim|Suleiman|Mehmed|Murad|Emmanuel|Emanuel|Amadeus|Casimir|Sigismund|Stephen|Eugene|Eugenius|Martin|Adrian|Hadrian|Celestine|Honorius|Alfred|Harold|Magnus|Eric|Olaf|Haakon|Mary|Anne|Isabella"
def kings(t):                                                                                                                                         # "Charles VII. of France", "Pope Julius II. found": the old stop behind the number is no end
    t=re.sub(rf"\b({KINGS}) ([IVX]{{2,}}|V|X)\b(?![.'’-]?[A-Z\d])(\.(?= [a-z]))?",lambda m:f"{m[1]} the {ordinal(big(m[2])).capitalize()}" if big(m[2]) else m[0],t)
    return re.sub(rf"\b({KINGS}) I(?:\.(?= [a-z])|(?=,|['’]s\b|;|\)| (?:of|and|was crowned|died|reigned)\b))",r"\1 the First",t)
def heading(h):
    """"XLII", "XLII. The Whiteness of the Whale", "CHAPTER XLII.": a heading that begins with a Roman numeral over 39 (the smaller ones have their rules in sentences.py), in words"""
    m=re.match(r"([IVXLC]+)(?=[.:]? |[.:]?$)",h); v=big(m[1]) if m else None
    return card(v).capitalize()+h[m.end():] if v and (v>39 or len(h)==len(m[0])) else h

# ---- references, half words, letters with numbers
REF=[(r"\bviz\b\.?,?","namely,"),(r"\bcf\. ","compare "),(r"\bCf\. ","Compare "),(r"(?<![\w.])(?:ca?|circ)\. ?(?=1[0-9]\d\d\b|[1-9]\d\d\b)","about "),(r"\b[Cc]haps?\. (?=\d)|\b[Cc]hs?\. (?=\d)",lambda m:("C" if m[0][0]=="C" else "c")+"hapter"+("s" if "s." in m[0] else "")+" "),(r"\b([Ff])igs?\. (?=\d)",lambda m:m[1]+"igure"+("s" if "s." in m[0] else "")+" "),
 (r"\b([Vv])ols?\. (?=\d)",lambda m:m[1]+"olume"+("s" if "s." in m[0] else "")+" "),(r"\b(\d+) vols\.",r"\1 volumes"),(r"\bEqs?\. (?=\(?\d)",lambda m:"Equation"+("s" if "s." in m[0] else "")+" "),(r"\b([Bb])k\. (?=\d|[IVXivx]+\b)",r"\1ook "),(r"\bMSS\b\.?",lambda m:dot(m,"manuscripts")),(r"(?<=[a-z\"”],) ed\. ","edited by "),(r"\b(\d+(?:st|nd|rd|th)|[Rr]ev\.) ed\.",lambda m:m[1].replace("rev.","revised").replace("Rev.","Revised")+" edition"),
 (r"(\d(?:st|nd|rd|th|d)?) inst\b\.?",lambda m:dot(m,m[1]+" instant")),(r"(\d(?:st|nd|rd|th|d)?) ult(?:o\b|\b)\.?",lambda m:dot(m,m[1]+" ultimo")),(r"(\d(?:st|nd|rd|th|d)?) prox\b\.?",lambda m:dot(m,m[1]+" proximo")),(r"(?<!Estimates )(?<!Estimate )\bNos\. (?=\d+(?:,| and| or| to|-))","numbers "),(r"\b([Tt])h['’] (?=[a-z])",r"\1he ")]
SLASHED=[(r"\b([Hh])e/she\b",r"\1e or she"),(r"\b([Ss])he/he\b",r"\1he or he"),(r"\b([Hh])is/her\b",r"\1is or her"),(r"\b([Hh])er/his\b",r"\1er or his"),(r"\b([Hh])im/her\b",r"\1im or her"),(r"\bs/he\b","he or she"),(r"(?<![\d/])24/7(?![\d/])","twenty-four seven"),(r"(?<![\d/])50/50(?![\d/])","fifty-fifty"),(r"(?<![\d/])9/11(?![\d/])","nine eleven")]
QUANT="men|people|persons|women|children|troops|soldiers|feet|miles|yards|pounds|dollars|tons|acres|years|days|hours|copies|words|pages|votes|horses|souls|inhabitants|families|houses|students|degrees|times|gallons|barrels|guns|ships|officers|and|of|to|or|in number|more|or more"
def year(n):
    a,b=divmod(int(n),100); return card(a)+(" hundred" if b==0 else (" oh " if b<10 else " ")+card(b))
def years(t):                                                                                                                                       # 1066, 1492, 1588: say.py knows the years from 1700 on
    t=re.sub(r"\b(A\.D\.|AD|anno|Anno|the year|years?|[Cc]irca|about the year|spring of|summer of|autumn of|winter of|fall of|end of|beginning of|January,?|February,?|March,?|April,?|May,?|June,?|July,?|August,?|September,?|October,?|November,?|December,?|(?:st|nd|rd|th),) (1[0-6]\d\d)\b(?!,\d|-\d)",lambda m:f"{m[1]} {year(m[2])}",t)
    t=re.sub(r"\b((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}(?:st|nd|rd|th)?,?) (1[0-6]\d\d)\b(?!,\d)",lambda m:f"{m[1]} {year(m[2])}",t)
    t=re.sub(rf"\b([Ii]n|[Ss]ince|[Uu]ntil|[Tt]ill|[Bb]y|[Bb]efore|[Aa]fter|[Ff]rom|[Dd]uring|[Ee]arly|[Ll]ate|[Aa]bout|of) (?!1000|(?<=[Bb]y )1\d00|(?<=of )1\d00|(?<=bout )1\d00)(1[0-6]\d\d)\b(?!,\d|-|\.\d|%| (?:{QUANT})\b)(?=[.,;:)]|\s+(?:the|he|she|it|they|we|I|his|her|by|with|when|at|on|under|for|from|a|an|this|that|was|were|had|[A-Z])\b|\s*$)",lambda m:f"{m[1]} {year(m[2])}",t)
    t=re.sub(r"(?<![\w-])(1[0-6]\d\d)-(1[0-7]\d\d)\b",lambda m:f"{year(m[1])} to {year(m[2])}",t); t=re.sub(r"(?<![\w-])(1[0-9]\d)(\d)-(\d)\b(?![\d.,%-])",lambda m:f"{year(m[1]+m[2])} to {year(m[1]+m[3])}" if m[3]>m[2] else m[0],t); return re.sub(r"(?<![\w-])(1[0-6]\d\d)-(\d\d)\b(?![\d-])",lambda m:f"{year(m[1])} to {year(m[1][:2]+m[2])}" if int(m[2])>int(m[1][2:]) else m[0],t)
def slashes(t):
    for a,b in SLASHED: t=re.sub(a,b,t)
    def f(m):
        a,b=int(m[2]),int(m[3])
        if not 0<a<b or b not in (2,3,4,5,6,7,8,9,10,12,16,32,64,100,1000) and not m[1] and not re.match(r" of (?:an?|the|his|her|its|their|all|one)\b|[ -]inch",t[m.end():]): return m[0]                            # "64/87 kinds", "Plan 5/61", "Law 10/59"
        if re.search(r"\b(?:on|since|from|until|by|dated|of|due|before|after)\s$",t[:m.start()]) and b<32 and a<13 and not m[1]: return m[0]                # "on 3/8" is a day
        return (m[1]+" and " if m[1] else "")+(re.sub("^one ","a ",part(a,b)) if m[1] else part(a,b))                                                      # 37 1/2: "and a half"
    return re.sub(r"(?<![\d/.$£-])(?:(\d{1,3})[ -])?(\d{1,2})/(\d{1,3})(?![\w/]|[-.]\d)",f,t)
def tokens(t):
    t=re.sub(r"(?<![\d.$£])(\d{1,2})\.([0-5]\d)(?= ?(?:[AaPp]\. ?[Mm]\.|[AP]M\b|o['’]clock))",r"\1:\2",t)                                                     # 6.40 P.M.
    t=re.sub(r"(?<![\w@/.'’$£&-])(?!A[45]\b|(?:C|F|B|A|T|O)(?:4|5|28|47|52|57|100|101|102|105|111|118|121|123|124|130|135|141)\b|M(?:14|16|48|60|79|113)\b)([A-Za-z])(\d{1,4})(?![\w@/]|-\d|\.\d)",lambda m:f"@{m[1].upper()}@ {m[2]}",t)                               # a14, B12, the M1
    t=re.sub(r"\bH2O\b","@H@ 2 @O@",t); t=re.sub(r"\b(CO|SO|NO|MI|CS|FM|PM|UB)(\d{1,2})\b(?![-/])",lambda m:" ".join(f"@{c}@" for c in m[1])+" "+m[2],t)                     # CO2, MI5
    t=re.sub(r"(?<![-\w])(\d{4})([A-Y])\b(?!['’.-]\w)",r"\1 @\2@",t)                                                                                          # Report 6028F
    return re.sub(r"(?<=\d)(ST|ND|RD|TH)\b",lambda m:m[1].lower(),t)                                                                                       # the 21ST ILLINOIS
LABELS="Table|Figure|Fig\\.|Exhibit|Chart|Map|Plate|Appendix|Problem|Example|Equation|Eq\\.|Section|Chapter|Page|Drawing|Form|Room|Flight|Highway|Interstate|Model|Apollo|Gemini"
def web(t):
    f=lambda x:re.sub(r"/"," slash ",re.sub(r"[-_]"," ",x.rstrip("/"))).replace("."," dot ")
    t=re.sub(r"\b([\w.+-]+)@([\w-]+(?:\.[\w-]+)+)\b",lambda m:f"{f(m[1])} at {f(m[2])}",t)
    return re.sub(r"\b(?:https?://)?(?:www\.)([\w-]+(?:\.[\w-]+)+(?:/[\w./-]*\w)?)|\bhttps?://([\w-]+(?:\.[\w-]+)+(?:/[\w./-]*\w)?)",lambda m:f(m[1] or m[2]),t)
PRONOUN=re.compile(r"\b(LET|GIVE|TELL|SHOW|JOIN|HELP|SAVE|LEAD|DELIVER|FORGIVE|MAKE|SEND|BEFORE|BETWEEN|BEHIND|AMONG|UPON|AROUND|OF) US\b(?! (?:FORCES|TROOPS|ARMY|NAVY|AIR|POLICY|GOVERNMENT|AID|MILITARY|INTERESTS|MARINES|EMBASSY|PERSONNEL))")
def everyday(t,other=False,sterling=False):
    t=web(signs(zips(alien(t)))); t=old(t,other); t=kings(t); t=money(t,sterling); t=measures(t,other); t=people(t); t=places(t,other); t=romans(t)
    for a,b in REF: t=re.sub(a,b,t)
    if other: t=years(slashes(t)); t=PRONOUN.sub(lambda m:m[1]+" us" if m[1]!="OF" or re.search(r"\b(?:ALL|BOTH|SOME|MOST|MANY|EACH|ONE|TWO|NONE) $",m.string[:m.start()]) else m[0],t)
    if other: t=re.sub(rf"\b({LABELS}) (\d{{1,3}})-(\d{{1,3}})\b(?![-\d])",r"\1 \2 dash \3",t)                                                                                 # Table 4-1 is no range, Tables 4-7 is one
    t=re.sub(r"\bLET US\b",lambda m:"LET us",t); return tokens(t)
