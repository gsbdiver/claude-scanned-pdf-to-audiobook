"""grammar.py -- which of two sounds a word has. The voice picks "the INcrease" or "to inCREASE", "that MAN" or "he said th't", by the part of speech that a small
tagger gives each word, and the tagger is wrong where the words around leave no doubt ("indicate that penetration is slow" was read with a strong THAT, "the will to
resist" with the weak will of "he will"). mend(M) corrects those tags before the sounds are looked up. It only acts where the neighbours decide the matter. Tried on 2.5 million words of the Pentagon Papers: 410 tags corrected, about 97 of 100 rightly."""
import re
SAID=set("""say says said saying state states stated stating believe believes believed believing think thinks thought thinking feel feels felt feeling hope hopes hoped hoping fear fears feared
expect expects expected expecting assume assumes assumed assuming conclude concludes concluded concluding indicate indicates indicated indicating suggest suggests suggested suggesting note notes noted noting
report reports reported reporting estimate estimates estimated estimating agree agrees agreed agreeing recommend recommends recommended recommending propose proposes proposed proposing urge urges urged urging
insist insists insisted insisting argue argues argued arguing claim claims claimed claiming maintain maintains maintained maintaining contend contends contended contending assert asserts asserted asserting
declare declares declared declaring announce announces announced announcing warn warns warned warning emphasize emphasizes emphasized emphasizing stress stresses stressed stressing mean means meant meaning
show shows showed shown showing demonstrate demonstrates demonstrated demonstrating prove proves proved proven reveal reveals revealed revealing disclose disclosed imply implies implied implying infer inferred
recognize recognizes recognized recognizing realize realizes realized realizing understand understands understood know knows knew known knowing learn learned learnt find finds found believe doubt doubts doubted
deny denied denying admit admits admitted acknowledge acknowledges acknowledged concede conceded confirm confirms confirmed confirming insure insures insured insuring ensure ensures ensured ensuring assure assures assured
assuring provide provides provided providing require requires required requiring request requested requesting ask asks asked asking direct directs directed directing order ordered decide decided determine determined
appreciate appreciates appreciated advise advised advising inform informed informing tell tells told telling remind reminded convince convinced persuade persuaded satisfied caution cautioned comment commented
observe observed observing predict predicted foresee foresaw anticipate anticipated calculate calculated judge judged hold holds held specify specified stipulate stipulated desire desires desired wish wishes
suppose supposing suspect suspected conceive conceived surmise surmised reasoned reasoning replied reply answered wrote writes writing added adding explained explaining pointed counseled arranged granted denying pledge pledged promise promised
establish established intend intended intends reaffirm reaffirmed reiterate reiterated repeated resolve resolved underline underlined underscore underscored out appear appears appeared seem seems seemed follows happen happens happened see seeing knew notwithstanding""".split())
FACT=set("""fact view belief hope feeling impression conclusion assumption understanding possibility probability likelihood danger risk chance chances evidence indication indications proof sign signs doubt confidence
condition proviso assurance assurances statement report reports proposal recommendation suggestion decision theory principle proposition argument thesis premise idea notion claim assertion warning agreement extent
judgment expectation hypothesis implication knowledge opinion clear certain sure likely unlikely possible probable essential important necessary imperative obvious evident true confident aware doubtful desirable
apparent so such now except provided given inevitable unfortunate vital convinced hopeful fearful afraid concerned conscious positive glad""".split())
SHORT=set("so such now except in provided given clear certain sure likely possible important necessary true".split())
POINTED=set("man woman afternoon evening morning day night week month year moment point date place country area kind sort way direction respect regard sense basis purpose end reason".split()); PREP=set("with than to from of by for on at like unlike under over during before after about into through against between within without toward towards since until behind upon via per all below above beneath beyond near if when whether because while although though".split())
BE=set("is was are were be been being".split()); GLAD=set("am rest rests remain remains remained feel feels felt not quite perfectly well very so seem seemed look looked live lived die heart's hearts more most sit".split()); ASIDE=set("however moreover therefore too also further furthermore short time example instance finally again thus indeed general particular nevertheless then first second third fact sum effect".split())
TOLD=set("inform informs informed informing tell tells told telling advise advises advised advising warn warns warned warning assure assures assured assuring remind reminds reminded convince convinces convinced persuade persuaded notify notified indicate indicates indicated declare declared recommend recommends recommended recommending suggest suggested report reported announce announced declaration".split())
TELEGRAPH=set("indicate indicates indicating indicated demonstrate demonstrates demonstrating demonstrated feel feels believe believes believing believed fear fears hope hopes hoping expected understand understands report reports reported state states stating stated show shows showing".split())
FINITE={"VBZ","VBP","VBD","MD"}; STOPS=set("which who whom whose when if because while before after until unless whereas although though as".split())
MODAL=set("will would shall should can could may might must cannot".split()); DO=set("do does did".split()); DET=set("the a an this these those any no some every each such another its his her their our your my".split())
AHEAD=set("obstacle obstacles obstruction obstructions barrier barriers blow blows key contribution contributions opposed opposition close due open lead leads led leading subject regard respect relation relating addition contrary alternative alternatives threat relative attributable attributed related reference".split())
# noun and verb with different sounds; the first group is a verb after "to" and at the head of an item whatever follows, the second also stands before nouns ("export earnings", "present strength")
FREE=set("conduct increase decrease exploit initiate coordinate reject insert invite protest delegate advocate convert transfer use".split())
OF=set("increase decrease estimate conduct record transfer import export use conflict contrast abuse protest project progress delegate object subject contract survey".split()); OF|={w+"s" for w in OF}
BOTH=set("deliberate implement duplicate associate separate alternate moderate confine refuse abuse excuse present subject object record export import contract project conflict produce permit escort survey estimate contest contrast compound combat progress rebel discount impact extract offset appropriate approximate suspect segment perfect intimate precipitate augment conscript purport console content close live read".split())
PAIR=FREE|BOTH|{w+"s" for w in FREE|BOTH}
CLOSE=set("cooperation co-operation support relations relationship relationships ties contact contacts coordination liaison friend friends association touch air collaboration consultation consultations attention watch proximity range examination look quarters scrutiny alliance link links personal working interest harmony control supervision surveillance to in enough".split())
def finite(M,i,n=16):                                                                                               # does a clause with a verb of its own follow?
    for k in M[i:i+n]:
        w=k.text.lower()
        if w in STOPS and not (w=="as" and i+1<len(M)) or re.fullmatch(r"[.;:?!]",w): return False
        if k.tag in FINITE: return True
    return False
def conj(M,low,i):
    """is this "that" the small word that opens a clause ("he said that aid was slow"), and not the one that points ("that aid was slow")?"""
    n=len(M); p=low[i-1] if i else ""; q=low[i+1] if i+1<n else ""; nt=M[i+1].tag if i+1<n else ""
    if not q or q in ("of","'s","’s","which","one","is","was") and not (q=="one" and low[i+2:i+3]==["of"] and (p in SAID or p in BE)) or re.fullmatch(r"\W+",q) or nt in ("CC","WDT","WP"): return False
    if q in POINTED or i==1 and p in BE|{"but","now","so","and","or","yet"} or p in PREP: return False
    if nt in FINITE: return bool(i) and M[i-1].tag in ("NN","NNS","NNP") and low[i-1] not in SAID                    # "the cause that was theirs"
    if nt=="RB" and i+2<n and M[i+2].tag in FINITE: return False
    k=i+1
    while k<n and M[k].tag in ("JJ","JJR","JJS","RB","VBN","VBG","CD","HYPH","NNP","NNPS","NN","NNS","CC") and k<i+9: k+=1
    head=M[k-1].tag if k>i+1 else ""; plain=nt in ("DT","PRP","PRP$","EX") or nt in ("NNS","NNPS") or head in ("NNS","NNPS") and "CC" not in [x.tag for x in M[i+1:k]] or nt=="CD" and q!="one" and p!="in" or nt=="NNP" and k<n and M[k].tag in FINITE and k==i+2
    if plain and (not i or p in (".",":",";",",") or True): return plain and (nt!="CD" or finite(M,i+1,40))            # no pointing "that" stands before "large groups", "the", "MACV was", "fifteen thousand"
    after=low[i+2] if i+2<n else "."
    if nt.startswith("NN") and (after in (".",",",";",":","and","or","?","!") or after in STOPS): return False         # "accept that view and ...", "reached that conclusion when"
    j=i-1 if p!="," else i-2; pw=low[j] if j>=0 else ""; earlier=any(low[x]=="that" and M[x].tag=="IN" for x in range(max(0,i-80),i-1))
    if nt in ("IN","TO"): return pw in SAID or pw in FACT or pw in BE and j>0 or p in ("and","or","but",";") and earlier
    if not finite(M,i+1,40): return p in SAID and p in TELEGRAPH and nt.startswith("NN")
    if p==",": return pw in ASIDE and j>1 and low[j-1]!="." or pw in FACT and pw not in SHORT or earlier
    if p in (";",":"): return earlier or p==":"
    if p in SAID or p in FACT or p in ("and","or","but") and earlier: return True
    if p in BE: return i>1 and not (i==1)
    if p=="even": return low[max(0,i-2)] in ("are","is","about","only","than")
    if i>1 and M[i-1].tag in ("NNP","PRP","NNS","NNPS","NN") and any(x in TOLD for x in low[max(0,i-9):i-1]): return True          # "informs the JCS that agreement has been reached"
    return False
def mend(M):
    low=[k.text.lower() for k in M]; n=len(M); log=[]
    def to(i,tag): log.append((i,M[i].tag,tag)); M[i].tag=tag
    for i,w in enumerate(low):
        p=low[i-1] if i else ""; q=low[i+1] if i+1<n else ""; t=M[i].tag; nt=M[i+1].tag if i+1<n else ""
        if w=="that":
            if t=="DT" and conj(M,low,i): to(i,"IN")
            elif t in ("IN","WDT") and (q=="which" or q=="of" and low[i+2:i+3] not in (["course"],["necessity"]) and p not in SAID): to(i,"DT")      # "that which occasioned", "that of the French"
        elif w=="will" and not t.startswith("NN"):
            if (p in ("the","its","his","their","our","your","my","own","political","national","popular","iron","free","good","enemy","of") or p in ("'s","’s","'")) and not (p in ("enemy","of","good","free") and nt in ("VB","PRP")) and q not in ("be","have","not","also","probably","continue","never","soon","then","now") or p in ("and","or") and low[i-2] in ("ability","capability","capacity","strength","determination","power","courage","means","desire","resources","unity"): to(i,"NN")
        elif w=="proceeds" and q=="from" and t!="VBZ" and (M[i-1].tag in ("NN","NNP","PRP") or i>1 and low[i-2] in ("this","that")) and p not in ("currency","piaster","sales","sale","tax","loan","dollar","export"): to(i,"VBZ")      # "this stand proceeds from"
        elif w=="used" and t=="VBD" and q=="to" and (i+2<n and M[i+2].tag in ("DT","PRP$") or p in ("and","or","proceeds","funds","money","resources")): to(i,"VBN")                          # "the proceeds used to support them": no habit
        elif w=="content" and t.startswith("NN") and (p in BE|GLAD or q in ("with","himself","herself","themselves","myself","ourselves","itself","yourself") or q=="to" and p not in DET): to(i,"JJ")                 # "to be content with", no contents there
        elif w in PAIR:
            verb=t.startswith("VB")
            if w=="close":
                if q=="of" and t!="NN": to(i,"NN"); continue                                                                                                                            # "Close of the First Day"
                if q in CLOSE and p not in MODAL|{"to","not","they","we","that"} and t not in ("JJ","RB") and not (q in ("to","in","air") and p in ("will","to")): to(i,"JJ")
                elif p=="a" and low[max(0,i-2)]=="to" and t!="NN" and not nt.startswith(("NN","JJ")): to(i,"NN")
                elif p=="to" and q in ("the","this","its","his","their","our","down","off","out","a","all","that") and not verb: to(i,"VB")
                continue
            if w in ("read","live","lives","reads","content","contents"): continue
            if (p in MODAL or p=="not" and i>1 and low[i-2] in MODAL|DO or p in DO and nt in ("DT","PRP","PRP$")) and not verb: to(i,"VB")
            elif p=="to" and q!="of" and not verb and (i<2 or low[i-2] not in AHEAD) and (nt in ("DT","PRP$","PRP") or q in ("all","any","such","both","each") or w in FREE and nt in ("JJ","NNS","NNP","IN","RB")): to(i,"VB")
            elif p in DET and verb and t not in ("VBG","VBN") and (p not in ("this","that","these","those","such","some","any","all") or nt in ("IN","MD","VBZ","VBD","CC") or re.fullmatch(r"[.,;:]",q or ".")): to(i,"NNS" if w.endswith("s") else "NN")
            elif q=="of" and t in ("VB","VBP","VBZ") and p not in MODAL|{"to","not"} and w in OF: to(i,"NNS" if w.endswith("s") else "NN")
            elif not verb and not w.endswith("s") and (i==0 or low[i-1] in (".",":") and not M[i].text.islower()) and (nt in ("DT","PRP$") or w in FREE-{"use"} and nt in ("JJ","NNS","NNPS") and not finite(M,i+1,40)): to(i,"VB")
    return log
