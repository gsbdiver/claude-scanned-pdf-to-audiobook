"""plain_words.py -- nrm(text): lower-case words only, every number written as its digits, so a text and its transcription can be
compared however the number was said ("eight eleven", "eight hundred eleven" and "811" all become 811)."""
import re, unicodedata
from num2words import num2words as nw
U = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
T = {w: 10 * i for i, w in enumerate("x x twenty thirty forty fifty sixty seventy eighty ninety".split()) if i > 1}
O = {nw(i, to="ordinal").replace("-", " ").split()[-1]: i % 10 if i > 20 and i % 10 else i for i in list(range(1, 32)) + [40, 50, 60, 70, 80, 90]}
def digits(W):                                      # a run of number words and figures -> digits
    out, tot, g, last = "", 0, None, ""
    def flush():
        nonlocal out, tot, g
        if g is not None or tot: out += str(tot + (g or 0))
        tot, g = 0, None
    for w in W:
        if w.isdigit() and (w[0] == "0" or len(w) > 3): flush(); out += w; last = "0"; continue
        if w in ("oh", "zero"): flush(); out += "0"; last = "0"; continue
        if w == "hundred":
            if g is not None and g >= 100 and last == "u" and g % 10: u = g % 10; g -= u; flush(); g = u       # "150, 300", not 153
            g = 100 if g is None else g * 100 if g < 100 else g; last = "h"; continue
        if w in ("thousand", "million", "billion"): tot += (1 if g is None else g) * {"t": 10 ** 3, "m": 10 ** 6, "b": 10 ** 9}[w[0]]; g = None; last = "k"; continue
        v = int(w) if w.isdigit() else U.get(w, T.get(w, O.get(w)))
        if g is None: g = v
        elif last == "h" and v < 100: g += v
        elif last == "t" and 0 < v < 10: g += v
        else: flush(); g = v
        last = "t" if 20 <= v < 100 and v % 10 == 0 else "u"
    flush(); return out
def nrm(t):
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).lower().replace("’", "'").replace("u.s.s.r.", "ussr").replace("u.s.", "us").replace("%", " percent").replace("percent age", "percentage"); t = re.sub(r"\betc\b\.?", "et cetera", t); t = re.sub(r"\b(?:[a-z]\.){2,}", lambda m: m[0].replace(".", ""), t)
    t = re.sub(r"\$([\d.,]+) (million|billion)", r"\1 \2 dollars", t); t = re.sub(r"\$([\d.,]*\d)", r"\1 dollars", t); t = re.sub(r"(?<=\d),(?=\d{3})", "", t)
    M = "january|february|march|april|may|june|july|august|september|october|november|december"      # "13-14 December" and "1965-1968" are said with "to"; "238-66" is not
    t = re.sub(r"\b(%s),? (twenty|thirty)[- ]second\b" % M, lambda m: m[1] + {"twenty": " 22", "thirty": " 32"}[m[2]], t); t = re.sub(r"\b(%s),? second\b(?=,|\.|$| (?:and|or|to|in|on|at|the|enclosing|requesting|nineteen)\b)" % M, r"\1 2", t)      # "August second" is written down as "August 2"
    t = re.sub(r"\b(\d+)-(\d+)(?= (?:%s)\b)" % M, r"\1 to \2", t); t = re.sub(r"\b(1[6-9]\d\d)-(1[6-9]\d\d)\b", r"\1 to \2", t)
    t = re.sub(r"\b(" + "|".join([*U, *T]) + r")e?s\b", r"\1 s", t); t = re.sub(r"(?<=\d)s\b", " s", t); t = re.sub(r"\bno\. (?=\d)", "number ", t)      # "fifty-twos", "52s"; "No. 2"
    t = re.sub(r"\b(\d+)(st|nd|rd|th)\b", r"\1", t); t = re.sub(r"(?<=\d)\.(?=\d)", " point ", t); t = re.sub(r"(\d+)", r" \1 ", t)
    t = t.replace("-", " ").replace("'", ""); t = re.sub(r"[^a-z0-9 ]", " ", t); out, run = [], []
    def end():
        if run: out.append(digits(run)); run.clear()
    W = [w for w in t.split() if w != "and"]
    for i, w in enumerate(W):
        num = w.isdigit() or w in U or w in T or w in ("hundred", "thousand", "million", "billion", "oh") or (w in O and w not in ("second",))
        nxt = W[i + 1] if i + 1 < len(W) else ""
        if num and not (w in ("million", "billion", "thousand", "hundred") and not run) and not (w == "oh" and not run and nxt not in U and nxt not in T and nxt != "oh"): run.append(w)
        else: end(); out.append(w)
    end(); return " ".join(x for x in out if x)
