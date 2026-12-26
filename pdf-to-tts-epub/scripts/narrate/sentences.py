"""sentences.py -- how a book is cut for the voice: headings said as "Chapter Two", "Section A", "Part 1"; sentences; and pieces
short enough for the voice (about 440 phonemes), split at the clause mark nearest the middle."""
import re
import spacy
from misaki import en,espeak
from say import say,plain,card,roman,ROM as RNUM,L,COMMON
from everyday import heading
from grammar import mend
UNPLACED=[]                                       # exact sounds that found no word of their own: make_script.py reports them, the voice says these words by its own rules
def tokenize(self,text,tokens,features):
    """Replaces misaki's own version (0.9.4), which gives every exact sound to the word after the right one once a marked letter is
    joined to its full stop: "A. NSAM 288" came out as "A. N-S-A-M ensam hundred eighty-eight", the "two" gone. Here each word is looked
    up, the full stop keeps its pause, and a sound that would hide other letters is not used but reported."""
    M=[en.MToken(text=k.text,tag=k.tag_,whitespace=k.whitespace_,_=en.MToken.Underscore(is_head=True,num_flags="",prespace=False)) for k in self.nlp(text)]
    mend(M)                                       # "indicate that aid was slow", "the will to resist": see grammar.py
    for m in M:
        if m.text in ("will","Will") and m.tag.startswith("NN"): m.phonemes="wˈɪl"; m._.rating=5
    if not features: return M
    y=spacy.training.Alignment.from_strings(tokens,[k.text for k in M]).y2x; at=[]; p=0
    for n in y.lengths: at.append([int(x) for x in y.data[p:p+n]]); p+=n
    for k,v in features.items():
        J=[j for j,x in enumerate(at) if k in x]; rest="".join(tokens[x] for j in J for x in at[j] if x!=k)
        if not J or re.search(r"\w",rest) or not str(v).startswith("/"): UNPLACED.append((tokens[k],text)); continue
        for i,j in enumerate(J): M[j]._.is_head=i==0; M[j].phonemes="" if i else v.lstrip("/")+rest; M[j]._.rating=5
    return M
en.G2P.tokenize=tokenize
# "ROCK-pigeon", "SWIM-bladder", "SCISSORS-grinder": the voice puts the main stress of a word with a hyphen on its longer half, usually the second; a compound of two nouns has it on the first
FULL=set("""all anti non pre post pro re co ex semi self half mid multi sub ultra quasi neo inter intra counter over under un out up down off on in by vice well ill full high low long short large small north south east west left right old new young great grand good bad black white red blue green
 grey gray brown yellow dark light deep first second third last next open free cold hot dry wet hard soft fast slow big little great-grand fellow master chief lieutenant major brigadier rear quarter one two three four five six seven eight nine ten twenty thirty forty fifty sixty hundred thousand upper lower inner outer
 main mock sham pseudo arch step twin double single triple gold silver iron steel brass copper tin sheet stone brick wood oak pine leather cotton silk wool woollen velvet paper patent glass marble rubber parent joint would could never ever ocean mountain moonlight christmas winter spring autumn midnight""".split())     # these leave it where it is: "half-HOUR", "old-FASHIONED", "sheet-IRON"
LATE=set("""pie pies pudding puddings iron leather hall general generals admiral admirals governor governors elect old high deep long wide thick tall free less like fold odd strong proof general-in-chief law hood president presidents marshal minister ministers colonel colonels secretary chief chiefs style wise wide
 sized shaped white black red blue green grey gray brown gold-plated war peace day night up down in out on off by to of and the a an away over through off-hand""".split())
PARTICLE=set("in out up down off over on by back backs behind away around round through offs outs ups downs".split()); SPAN=set("day days night week month year hour life century mile".split())
PASSIVE=re.compile(r"(?:[a-z]{2,}ed|ridden|stricken|driven|beaten|eaten|frozen|woven|broken|shaken|taken|given|written|hidden|grown|blown|flown|thrown|worn|torn|born|borne|shorn|made|built|bound|fed|led|bred|felt|bent|spun|won|swept|clad|lit|struck|stuck|hung|cut|laid|paid|fought|bought|taught|sprung|shod|strewn|hewn|girt|set)$")
MATTER=set("steel stone silver velvet paper glass marble rubber ocean mountain winter spring christmas moonlight copper leather wood".split())                    # these may still head "GLASS-like", "OCEAN-going"
STAND=set("end acting female male secure timid lurid haphazard thrice strung ker mr mrs dr st north south east west france vietnam".split())                  # "end-OCTOBER", "acting-QUARTERMASTER"
def compound(A,B):
    a,b=A.text.lower(),B.text.lower()
    if not a.isalpha() or not b.isalpha() or a in STAND or b in ("united","errant","total","tight") or a in SPAN and b in ("in","out","end"): return False
    if b in PARTICLE and A.tag in ("NN","VB","VBP","JJ","VBZ") and not re.search(r"(?:ed|en|ing|er|ly)$",a) and a not in FULL|{"pent","worn","run","hard","far","near","close","well","hand","step","head","face","eye","one"} or a=="built" and b=="in" or a in ("carry","turn","take","over","under","stay","spill") and b in PARTICLE: return True        # a TAKE-over, the LAY-out; but "broken-DOWN"
    if b=="like" and len(a)>2 and a not in FULL-MATTER: return True                                                                                                                                                                                         # HAWK-like
    if b=="long" and a in SPAN: return True
    if a in ("by","cross","sub") and B.tag in ("NN","NNS","NNP","VBD","VBN","VBG","VBZ","VB","VBP") and not re.search(r"(?:al|ic|ive|ous)$",b) and b not in ("section","sections","country","purposes","examine","examined","examination","border","channel","party"): return True          # by-laws, cross-currents, sub-committees
    if a in ("in","on") and b.endswith("ing"): return True
    if A.tag in ("NN","NNS","NNP") and a not in FULL-MATTER and b not in LATE and (PASSIVE.match(b) or a in MATTER and b.endswith("ing")) and len(a)>2: return True                                                                                          # heart-felt, sun-lit, ocean-going
    if a in FULL or b in LATE or len(a)<2 or len(b)<3 or not a.isalpha() or not b.isalpha() or a==b or A.tag in ("JJR","JJS","RB","RBR","RBS","CD","IN","DT","PRP","PRP$","MD","CC","TO","WDT","WP","WRB","UH","VBD","VBN","NNP","NNPS") or a.endswith("ly") or re.search(r"(?:ed|en|ous|ful|al|ic|ive|able|ible|ish|less)$",a) and A.tag not in ("NN","NNS"): return False
    noun=lambda t,w: t in ("NN","NNS") or t in ("VB","VBP","VBZ","JJ") and w in SIMPLE
    return noun(A.tag,a) and (noun(B.tag,b) or B.tag in ("VBG","NNP","NNPS") or re.search(r"(?:er|ers|or|ors|ing|ings)$",b)) or A.tag=="VBG" and noun(B.tag,b)
SIMPLE=set("swim wash try spy whip tail wind watch saw work play pay pick hitch slip guard drift dip flood life log rock water fire land sea ship boat house stock shot seed oil wagon horse cow dog cat tree leaf egg hen bee wasp ant bird fish whale harpoon mast deck sail school church court town farm field mill wheel".split())
_resolve=en.G2P.resolve_tokens
def resolve(tokens):
    T=[k for k in tokens if k.phonemes and re.search("[A-Za-z]",k.text)]
    if len(T)==2 and len(tokens) in (3,4) and any(k.text in ("-","\u2010","\u2011") for k in tokens) and all("ˈ" in k.phonemes for k in T) and compound(*T):
        for k in tokens:
            if k.phonemes is None: k.phonemes="" if all(c in en.SUBTOKEN_JUNKS for c in k.text) else k.text; k._.rating=3
        T[1].phonemes=en.apply_stress(T[1].phonemes,-0.5); return
    return _resolve(tokens)
en.G2P.resolve_tokens=staticmethod(resolve)
G=en.G2P(trf=False,british=False,fallback=espeak.EspeakFallback(british=False))
ROM=dict(zip("I II III IV V VI VII VIII IX X".split(),"One Two Three Four Five Six Seven Eight Nine Ten".split()))
ROMAN3=False     # True when the volume's Summary has "### I. ..." for the chapters it sums up (IV.C.8 has)
LEVELS=set()     # the heading levels where "I.", "V." and "X." are numbers, because "II.", "III." or "IV." stands at the same level
def scan(blocks):
    for b in blocks:
        m=re.match(r"(#+) ([IVX]{2,})\. ",b)
        if m and re.fullmatch(RNUM,m[2]): LEVELS.add(len(m[1]))
def answers(B):
    """In an interview "Q." and "A." are Question and Answer; an "A." that no "Q." came before is a letter in a list."""
    out=[]; q=False
    for b in B:
        m=re.match(r"((?:> )?)([\"“]?)([A-Z])\. (?=\S)",b)
        if b.startswith("#") or (m and m[3] not in "QA"): q=False
        elif m and m[3]=="Q": q=True
        if m and q and m[3] in "QA": b=m[1]+m[2]+("Question. " if m[3]=="Q" else "Answer. ")+b[m.end():]
        out.append(b)
    return out
FIRST=set("John Henry Graham Freeman Grant Park Dean Drew Frank Mark Bill Jack Pat Art Gene Glen Dale Earl Guy Chase Miles Ray Victor Royal Ward Rob Will Chester Hope".split())
def named(r):
    """is the letter before r the initial of a name ("J. | Lawton Collins"), and not a letter of a list ("C. | Military Assistance")?"""
    m=re.match(r"([A-Z][a-z]+) (?:Mc|Mac|Le |De |de |O')?[A-Z][a-z]+",r); return bool(m) and (m[1] in FIRST or m[1].lower() not in COMMON)
def letters(B):
    """"i." opens a list as "one", but it is the letter I after "h."; "M." after "L." is no Monsieur, "V." after "U." no five; an initial at the head of a line ("J. Lawton Collins") is no letter of a list and loses its full stop"""
    P=re.compile(r"((?:> )?[\"“']?)(\(?)([A-Za-z])([.)]) (?=\S)"); at=[P.match(b) for b in B]; last={}; out=[]
    for j,(b,m) in enumerate(zip(B,at)):
        if b.startswith("#"): last={}
        if m and not (m[2] and m[4]=="."):
            c=m[3]; k=(c.isupper(),m[2],m[4]); prev=last.get(k,"")
            if c in "ivxIVXM" and prev and ord(c)-ord(prev)==1: b=f"{m[1]}@{c.upper()}@. "+b[m.end():]
            elif c.isupper() and not m[2] and m[4]=="." and c!="A" and ord(c)-ord(prev or "@")!=1 and named(b[m.end():]) and not any(x and x[3]==chr(ord(c)+1) and x[4]=="." for x in at[j+1:j+25]) and c not in "MIVX": b=f"{m[1]}@{c}@ "+b[m.end():]
            last[k]=c
        out.append(b)
    return out
def behind(B,name=""):
    """a note between a colon and the quotation that belongs to it goes behind the quotation"""
    out=list(B); k=0
    while k<len(out):
        if out[k].startswith(("#","[Note","> ")) or not re.search(r"(?:[:,]|\bthat)$",out[k]): k+=1; continue
        i=k+1
        while i<len(out) and out[i].startswith("[Note"): i+=1
        e=i
        while e<len(out) and out[e].startswith("> "): e+=1
        if i>k+1 and e>i: print("note moved behind its quotation:",name,"|",out[k][-50:],"|",out[k+1][:50]); out[k+1:e]=out[i:e]+out[k+1:i]
        k=e if e>i else k+1
    return out
def head(h):
    n=len(h)-len(h.lstrip("#")); h=heading(h.lstrip("# ").rstrip(". :")); h=re.sub(r"\.\"$","\"",h)
    m=re.match(r"([IVX]+)\. (.*)",h)
    if m and re.fullmatch(RNUM,m[1]) and (n==2 or (n==3 and ROMAN3)): return f"Chapter {ROM.get(m[1]) or card(roman(m[1])).capitalize()}. {m[2]}."
    if m and re.fullmatch(RNUM,m[1]) and (n in LEVELS or len(m[1])>1): return f"{card(roman(m[1])).capitalize()}. {m[2]}."
    m=re.match(r"([A-Z])\. (.*)",h)
    if m: return f"Section @{m[1]}@. {m[2]}."
    m=re.match(r"(\d{1,2})\. (.*)",h)
    if m: return f"{'Section' if n==3 else 'Part'} {m[1]}. {m[2]}."
    m=re.match(r"([a-z])\. (.*)",h)                               # "#### g. NSC 177 Annex ...": the letter, not a word
    if m: return f"Point @{m[1].upper()}@. {m[2]}."                    # a letter alone is not understood ("A." is heard "Hey")
    return h+"."
LABEL=set("reference ref enclosure paragraph para case zone zones option options section sections alternative alternatives part program programs package annex plan course courses appendix tab tabs chapter phase map point figure table group category type class one two three four five six seven eight nine ten".split())
START=set("Monsieur Messieurs Initially However Besides Use Moreover Nevertheless Yet Although Despite Several Perhaps Finally Furthermore Accordingly Hence Indeed Thereafter Instead Later Also The In It This That These Those But And A An He She They We If On For By At As To So Not Nor Or What When While Where Which Who How Why There Here Then Thus Now No Yes All Some Any Each Our Your His Her Its Their Since Because Although After Before With From Under Over Such Even Only One Two Three I You".split())
def cut(t):
    """sentences; but "Mr. | Bell", "William J. | Porter" and "R. | W. Komer" are not sentence ends (the voice fell and paused there)"""
    out=[]; a=0
    for m in re.finditer(r"(?<=[.?!])\s+(?=[A-Z\[])",t):
        left=plain(t[a:m.start()]); w=re.match(r"\[?([A-Za-z.'-]+)",t[m.end():]); w=w[1] if w else ""
        if re.search(r"(?:^|[\s,])(?:Mr|Mrs|Ms|Dr|Messrs|St|Lt|Gen|Col|Maj|Capt|Brig|Prof|Sen|Rep|Gov|Adm)\.$",left): continue
        i=re.search(r"(?:(\S+)\s+)?(?<![A-Za-z.])((?:[A-Z]\.)+)$",left)
        if i and w not in START and (i[1] or "").strip(",;:").lower() not in LABEL and not re.search(r"\b[A-Z],? (?:and|or) [A-Z]\.$",left): continue
        out.append(t[a:m.start()]); a=m.end()
    return out+[t[a:]]
NUM="|".join(sorted({card(n).capitalize() for n in range(1,100)},key=len,reverse=True)); KIND="Chapter|Section|Part|Point|Paragraph|Annex|Enclosure|Appendix|Tab|Article|Item|Step|Phase|Exhibit|Volume|Book|Document|Table|Figure|Map"
LAB0=rf"((?:(?:{KIND}) (?:[A-Z]|{NUM}|{NUM.lower()})|{NUM}|[A-Z]|Question|Answer)[.])"; LAB=re.compile(LAB0+r" (?=\S)")         # a list letter or number at the head of a phrase
def sents(t):
    s=cut(t); P=[plain(x) for x in s]; out=[]; hd=[m[1] if m else "" for m in (re.match(r"([A-Z])\.(?: |$)",x) for x in P)]
    def item(i):                                                                                                   # "... in force. B. The GVN is weak." has a list, "He left. J. Lawton Collins stayed." a name
        k=[h for h in hd[:i] if h][-1:]; n=[h for h in hd[i+1:] if h][:1]
        return bool(k and ord(hd[i])-ord(k[0])==1 or n and ord(n[0])-ord(hd[i])==1) or not named(P[i][2:].strip() or P[i+1] if i+1<len(P) else P[i][2:].strip())
    for i,x in enumerate(s):
        if i and hd[i]: x=re.sub(r"^([A-Z])\.(?= |$)",lambda m:f"[{m[1]}](/{L[m[1]]}/)"+("." if item(i) else ""),x)      # the letter of a list keeps its stop, an initial has none
        p=plain(x); last=plain(out[-1]) if out else ""; lab=LAB.match(p) or re.fullmatch(LAB0,p)
        if out and (re.fullmatch(LAB0,last) or len(last)<25 and not lab): out[-1]+=" "+x                           # "B. | The GVN is weak."; "They came. | They left."
        else: out.append(x)
    if len(out)>1 and len(plain(out[-1]))<7: x=out.pop(); out[-1]+=" "+x        # a lone short word at the end ("Lodge.") is said badly by itself
    return out
# a sentence that runs on without any mark is read in one flat breath: a comma goes in where a reader would breathe
BREATH=235                                        # letters without a mark (about as many phonemes, 16 seconds) before one is put in; 0 = never
B1=re.compile(r" (?=(?:and that (?!is\b|was\b|of\b)|(?<! is )(?<! are )(?<! was )(?<! were )(?<! be )(?<! been )(?<! cannot )(?<! all )(?<! none )(?<! nothing )(?<! anything )but |because |although |whereas |so that |so as (?:not )?to |in order that |(?<! and )(?<! or )(?<! but )unless |together with |and also |thus (?!far)|(?<! and )thereby |and therefore |and (?:thus|thereby|unless) |and [a-z]+ed (?:that|the|a|an|his|its|their|to|it|him|them|whether|in|on|by|upon) |(?<! by )(?<! in )(?<! of )(?<! for )(?<! without )(?<! and )(?<! or )(?<! but )(?<! manner )(?:pointing|fearing|giving|picturing|stating|saying|adding|requesting|suggesting|noting|indicating|leaving|urging|including|according|insofar|inasmuch) ))")
B2=re.compile(r"(?<! into)(?<! within)(?<! among)(?<! between)(?<! against)(?<! without)(?<! during)(?<! toward)(?<! towards)(?<! after)(?<! before)(?<! about)(?<! beyond)(?<! across)(?<! behind)(?<! in)(?<! by)(?<! to)(?<! of)(?<! for)(?<! on)(?<! at)(?<! with)(?<! from)(?<! under)(?<! upon)(?<! over)(?<! than)(?<! through)(?<! that)(?<! long)(?<! largely)(?<! partly)(?<! simply)(?<! many)(?<! same)(?<! such)(?<! and)(?<! but)(?<! or)(?<! only)(?<! even)(?<! just)(?<! those)(?<! he)(?<! so) (?=(?:(?:(?:in|by|of|for|on|at|from|under|upon|over|through|into|within|among|between|against|without|during|toward|towards|after|before|about|beyond|across|behind) )?which |who |where |when |while |if |as (?:it|he|they|we|I|she|though|if|soon) |in order to |rather than |and (?:would|will|is|are|was|were|has|have|had|it|he|they|we|I|not|might|could|should|must|may|did|does|do|then|so|of the|to|by|until|from|for|with) |or (?:to|that|if|would|will) ))")
PUT=[]
BY_HAND=[]                                        # say_project.py: BREATHS=["last words|next words", ...]: a comma for the voice where a speaker would breathe (scriptcheck.py lists the sentences that need one)
try:
    import say_project as _sp; BY_HAND=[tuple(x.split("|")) for x in getattr(_sp,"BREATHS",[])]
except ImportError: pass
def by_hand(s):
    for l,r in BY_HAND: s=s.replace(l.rstrip()+" "+r.lstrip(),l.rstrip()+", "+r.lstrip())
    return s
def breath(s):
    if not BREATH: return s
    out=[]
    for x in re.split(r"((?<=[,.;:?!])\s+)",s):
        n=len(plain(x))
        if n<=BREATH: out.append(x); continue
        best=None
        for r,bonus in ((B1,.28),(B2,0)):
            for m in r.finditer(x):
                if x.count("](/",0,m.start())!=x.count("/)",0,m.start()): continue       # not inside a given sound
                k=len(plain(x[:m.start()]))/n
                if k<.2 or k>.85: continue
                c=abs(k-.5)-bonus+(.2 if re.match(r" (?:(?:in|by|of|for|on|at|from|under|upon|over|through) )?(?:which|who) ",x[m.start():]) else 0)      # "many who disagreed", "conditions which might preclude": such a clause belongs to the word before it
                if best is None or c<best[0]: best=(c,m.start())
        if not best: out.append(x); continue
        l,r=x[:best[1]],x[best[1]+1:]; PUT.append(" ".join(plain(l).split()[-4:])+" , "+" ".join(plain(r).split()[:4])); out.append(breath(l+",")+" "+breath(r))
    return "".join(out)
def pieces(s,first=True):
    if first: s=breath(by_hand(s))
    p,_=G(s); p=p.replace("ɹɹ","ɹ")
    if re.search(r"[.?!]$",plain(s).rstrip()) and not re.search(r"[.?!]$",p.rstrip()): p=p.rstrip()+"."      # "Zone D." lost its full stop
    if len(p)<=440: return [p]
    # split a very long sentence at the clause mark nearest its middle
    c=[m.end() for m in re.finditer(r"[;:,] ",s)]
    if not c: return [p]
    b=min(c,key=lambda i:abs(i-len(s)/2)-(40 if s[i-2] in ";:" else 0)); return pieces(s[:b].strip(),False)+pieces(s[b:].strip(),False)
