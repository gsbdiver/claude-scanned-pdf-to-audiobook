#!/usr/bin/env python3
"""soundcheck.py BOOK.json [--names] [--all] -> words whose sound ought to be read once by eye before recording, each word once, with how often and one place.
  CMU     the voice's dictionary and the CMU Pronouncing Dictionary disagree on a consonant, the stressed syllable or its vowel ("obstacle" with a z).
          About one in three is a real fault; the rest are second pronunciations. A fault goes into SOUNDS of say_project.py, or into english_sounds.py if it is an ordinary word.
  HYPHEN  a compound with its main stress on the last part ("decision-MAKERS", "war-TIME"): noun compounds have it on the first part, "well-known" and "large-scale" may stay
  ENDING  a word that does not sound like its own stem plus the ending ("stock-pulling" for "stockpiling")
  TWO     one spelling said in two ways in this book, each with a place ("the INcrease", "to inCREASE"): is each in its place?
  SPELLED a word in capitals, with a vowel in it, that is said letter by letter and stands on no list: an acronym, or a name written in capitals ("DE SOTO", "DAVEY CROCKETT")?
  ASWORD  a word in capitals that is said as the ordinary word: is it one ("GOA", the Government of Australia; "HMM", a helicopter squadron)?
--names   also NAME, every word that dictionary does not have, with its sound: names, coinages, foreign words (look them up: index of the book, Foreign Relations, "Say How?" of the Library of
          Congress), and ENGLISH, one line with the names in mid-sentence that the voice says as English ones (Jean, Georges, Laurent: whose are they?).
Words that english_sounds.py, vietnam_names.py or say_project.py already settle are left out unless --all. Needs: pip install cmudict
"""
import argparse, collections, json, os, re, sys
import cmudict
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("book"); ap.add_argument("--names", action="store_true"); ap.add_argument("--all", action="store_true"); a = ap.parse_args()
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]; D = cmudict.dict(); KNOWN = set()
if not a.all:
    for m in ("english_sounds", "vietnam_names", "say_project"):
        try: M = __import__(m)
        except ImportError: continue
        for t in ("SOUNDS", "PHRASES"): KNOWN |= {w.lower() for k in getattr(M, t, {}) for w in [k] + k.split()}
V = dict(AA="ɑ", AE="æ", AH="ʌ", AO="ɔ", AW="W", AY="I", EH="ɛ", ER="ɜ", EY="A", IH="ɪ", IY="i", OW="O", OY="Y", UH="ʊ", UW="u")
K = dict(B="b", CH="ʧ", D="d", DH="ð", F="f", G="ɡ", HH="h", JH="ʤ", K="k", L="l", M="m", N="n", NG="ŋ", P="p", R="ɹ", S="s", SH="ʃ", T="t", TH="θ", V="v", W="w", Y="j", Z="z", ZH="ʒ"); VOW = "ɑæʌɔWIɛɜAɪiOYʊuəᵻᵊɐ"
def cm(p):
    o = []
    for x in p:
        m = re.match(r"([A-Z]+)(\d?)", x)
        if m[2] == "": o.append(("c", K[m[1]], ""))
        else: o += [("v", V[m[1]], m[2])] + ([("c", "ɹ", "")] if m[1] == "ER" else [])
    return o
def mi(s):
    o = []; st = "0"
    for c in re.sub(r"(?<=[IWY])ə(?=[ɹl])", "", s).replace("uə", "uwə").replace("T", "t").replace("ɾ", "t").replace("ʔ", "t"):
        if c in "ˈˌ": st = "1" if c == "ˈ" else "2"
        elif c in VOW: o.append(("v", c, st)); st = "0"
        elif c.isalpha(): o.append(("c", c, ""))
    return o
sk = lambda x: re.sub(r"(.)\1", r"\1", re.sub("[wj]", "", "".join(e[1] for e in x if e[0] == "c")).replace("d", "t").replace("nʧ", "nʃ").replace("ŋk", "nk")); syl = lambda x: sum(e[0] == "v" for e in x)          # a flap: t and d alike
def stress(x):                                                                       # every syllable with the main stress: its place from the front, from the end, its vowel
    v = [e for e in x if e[0] == "v"]; return [(k, k - len(v), e[1]) for k, e in enumerate(v) if e[2] == "1"]
SAME = [set("ɑɔ"), set("ʌə"), set("ɜəʌ"), set("ɛæA"), set("iɪᵻ"), set("uʊ"), set("ɔO")]; vs = lambda p, q: p == q or any(p in s and q in s for s in SAME)
MONTHS = set("January February March April May June July August September October November December Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()); W = collections.defaultdict(dict); U = {}; N = collections.Counter()
for n, ev in json.load(open(a.book, encoding="utf-8")):
    S = []
    for k, v, x in ev:
        if k == "p":
            if x or not S: S.append([x, v])
            else: S[-1][1] += " " + v
    for x, v in S:
        w, u = x.split(), v.split()
        if len(w) != len(u): continue
        for i, (p, q) in enumerate(zip(w, u)):
            p = re.sub(r"^\W+|[^\w'’]+$", "", p)
            if re.search(r"['’]s?$", p): continue                                       # a possessive sounds like its word with an s
            q = re.sub(r"[.,;:?!…\"]", "", q)
            if re.fullmatch(r"[A-Z]{3,}", p): U.setdefault(p, [q, 0, f"{n}: {' '.join(w[max(0, i - 3):i])} [{w[i]}] {' '.join(w[i + 1:i + 4])}"])[1] += 1
            elif re.fullmatch(r"[A-Z][a-z]{2,}", p) and i and not re.search(r"[.?!:;]$", w[i - 1]): N[p] += 1
            if re.search("[A-Za-z]{2}", p) and not re.fullmatch(r"[A-Z]{2,}s?", p): W[p.lower()].setdefault(q, [0, f"{n}: {' '.join(w[max(0, i - 3):i])} [{w[i]}] {' '.join(w[i + 1:i + 4])}"])[0] += 1
C = collections.Counter(); known = lambda w: w in KNOWN
def say(k, *x): C[k] += 1; print(f"{k:6}", *x)
FN = set("a an the to of for from and or as at but by can could do does he her him his i if in into is it its me my no nor not on our shall she should so some than that their them there these they this those through us was we were what when where which who will with would you your be been being has have had are am".split())
for w in sorted(W):
    if known(w) or w in FN or re.search(r"(?:teen|teenth|tieth)$", w): continue
    P = D.get(w) or D.get(w.replace("'", ""))
    if "-" in w:
        if re.match(r"(?:twen|thir|for|fif|six|seven|eigh|nine)t?y-|(?:anti|non|pre|post|pro|re|co|ex|semi|self|all|inter|intra|multi|sub|ultra|quasi|neo|mid|counter|over|under|un|vice|well|ill|full|half|high|low|long|short|large|small|north|south|east|west|first|second|third|one|two|three|four|five|much|so|ever|far|most|more|less|then|now|not|[a-z]+[aeio]|[a-z]+ly)-", w) or re.search(r"(?:ed|en|ful|less|like|wide|ist|ic|ous|al|an|ese)$", w): continue
        for q, (c, x) in W[w].items():
            if "ˈ" in q and syl(mi(q)) > 1 and stress(mi(q)) and stress(mi(q))[0][0] >= max(1, syl(mi(q)) // 2): say("HYPHEN", w, q, f"x{c} |", x)
        continue
    if not P:
        if a.names:
            for q, (c, x) in W[w].items(): say("NAME", w, q, f"x{c} |", x)
        continue
    for q, (c, x) in W[w].items():
        m = mi(q); why = []
        for p in P:
            y = cm(p); r = [] if sk(m) == sk(y) else ["consonants"]; X = [(u, z) for u in stress(m) for z in stress(y) if u[0] == z[0] or u[1] == z[1]]
            if stress(m) and stress(y) and not X: r.append("stress")
            elif X and not any(vs(u[2], z[2]) for u, z in X): r.append("vowel")
            why.append(r)
        if min(map(len, why)): say("CMU", w, q, f"x{c} | {' '.join(P[0])} | {', '.join(min(why, key=len))} |", x)
import sentences as T
ph = lambda w: T.G(w)[0].strip(); G = T.G.lexicon; plain = lambda s: re.sub(r"[ˈˌ]", "", s).replace("T", "t")
for w in sorted(W):
    if known(w) or "-" in w: continue
    for s in ("ing", "ed", "er", "ers", "ly", "ment", "ments"):
        if not w.endswith(s) or len(w) < len(s) + 4 or D.get(w): continue
        b = w[:-len(s)]; c = [x for x in [b, b + "e"] + ([b[:-1]] if b[-1] == b[-2] else []) + ([b[:-1] + "y"] if b.endswith("i") else []) if x in W or x in G.golds or x in G.silvers]
        for q in W[w]:
            if c and not any(plain(ph(x))[:min(len(plain(ph(x))) - 1, len(plain(q)))] == plain(q)[:min(len(plain(ph(x))) - 1, len(plain(q)))] for x in c): say("ENDING", w, q, "<", c[0], ph(c[0]), "|", W[w][q][1])
for w in sorted(W):
    X = {q: v for q, v in W[w].items()}; k = {re.sub(r"[ˌ]", "", q) for q in X}
    if len({(tuple(stress(mi(q))), sk(mi(q))) for q in X if "ˈ" in q}) > 1 and w not in FN and len(k) > 1: say("TWO", w, " || ".join(f"{q} x{c}: {x}" for q, (c, x) in sorted(X.items(), key=lambda t: -t[1][0])[:3]))
from say import letters, ACR, PH, COMMON; bare = lambda s: re.sub(r"[ˈˌ]", "", s)
for p, (q, c, x) in sorted(U.items(), key=lambda t: -t[1][1]):
    if p in ACR or p in PH and not a.all or re.fullmatch("[IVXLC]+", p): continue
    if bare(q) == bare(letters(p)):
        if re.search("[AEIOUY]", p): say("SPELLED", p, f"x{c} |", x)
    elif p.capitalize() not in PH: say("ASWORD", p, q, f"x{c} |", x)
if a.names: print("ENGLISH", "; ".join(f"{w} {c}" for w, c in sorted(N.items()) if D.get(w.lower()) and w.lower() not in KNOWN and not {w.lower(), w.lower()[:-1], w.lower()[:-2], w.lower()[:-3] + "y"} & COMMON and w not in MONTHS))
print(", ".join(f"{v} {k}" for k, v in C.most_common()) or "nothing to look at", "|", len(W), "different words")
