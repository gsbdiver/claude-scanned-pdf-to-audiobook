#!/usr/bin/env python3
"""smallwords.py PLAN.json HEARD_DIR LOG_DIR [PART ...] -> what listen_back.py hides or cannot see, from the hearing it has kept (--heard HEARD_DIR/PART.json). No model needed.
  NOT    a negation (not, no, never, nor, cannot, without, n't ...) that is in the text and was not heard, or the other way round: listen to every one
  YEAR   a year that stands in the script more or less often than it was heard ("in 1950. 2. Details" is written down as one long figure: look before you believe)
  SMALL  a small word heard as another one, lost or added (in/and, an/and, on/and, or/and, of, the): the voice swallows some between two names ("Laos and South Vietnam");
         those that change the sense get a sound with a stress in say_project.py ("Laos and South": "... ˈænd ...")
Script and hearing of a whole part are aligned at once, so nothing can drift. LOG_DIR holds the timing logs of the sections (render.py), HEARD_DIR one file a part.
"""
import collections, json, os, re, sys
import jiwer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plain_words import nrm
P, HD, LD, *want = sys.argv[1:]; C = collections.Counter()
SM = set("in and or on of to for with from by at an is are was were be been as but if that than then this these those can will would has had have a the".split()); THE = {"a", "the", "an"}
NEG = set("not no never cannot cant dont didnt doesnt isnt wasnt wont wouldnt couldnt shouldnt arent werent hasnt havent hadnt neednt nor neither without none nothing nobody nowhere".split())
words = lambda s: [{"qandq": "and"}.get(w, w) for w in re.sub(r"[^a-z0-9' ]", " ", nrm(re.sub(r"(?i)\band\b", "qandq", s)).lower()).split()]; bare = lambda w: w.replace("'", "")
def say(k, *x): C[k] += 1; print(f"{k:5}", *x)
for name, title, secs in json.load(open(P, encoding="utf-8"))["parts"]:
    f = f"{HD}/{name}.json"
    if want and name not in want or not os.path.exists(f): continue
    y, at, x, sec = [], [], [], []
    for key, h in sorted(json.load(open(f, encoding="utf-8")).items(), key=lambda t: float(t[0].split("-")[0])): w = words(h); y += w; at += [float(key.split("-")[0])] * len(w)
    for s, _ in secs: w = words(" ".join(e[1] for e in json.load(open(f"{LD}/{s}.json", encoding="utf-8")))); x += w; sec += [s] * len(w)
    Y = [collections.Counter(w for w in z if re.fullmatch(r"1[789]\d\d", w)) for z in (x, y)]; d = {q: (Y[0][q], Y[1][q]) for q in sorted(set(Y[0]) | set(Y[1])) if Y[0][q] != Y[1][q]}
    if d: say("YEAR", name, "written, heard:", d)
    for q in jiwer.process_words(" ".join(x), " ".join(y)).alignments[0]:
        if q.type == "equal": continue
        p, r = x[q.ref_start_idx:q.ref_end_idx], y[q.hyp_start_idx:q.hyp_end_idx]; n = {bare(w) for w in p} & NEG ^ {bare(w) for w in r} & NEG
        if not n and (not (set(p) | set(r)) & SM or len(p) > 3 or len(r) > 3 or set(p) | set(r) <= THE): continue
        t = at[min(q.hyp_start_idx, len(at) - 1)] if at else 0
        say("NOT" if n else "SMALL", f"{name} {int(t // 60)}:{int(t % 60):02d} {sec[min(q.ref_start_idx, len(sec) - 1)]} | {' '.join(x[max(0, q.ref_start_idx - 5):q.ref_start_idx])} [{' '.join(p)}] {' '.join(x[q.ref_end_idx:q.ref_end_idx + 5])} | heard [{' '.join(r)}]")
print(", ".join(f"{v} {k}" for k, v in C.most_common()) or "nothing to look at")
