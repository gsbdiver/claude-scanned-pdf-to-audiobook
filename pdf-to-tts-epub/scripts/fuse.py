"""fuse.py -- two-reader fusion of Tesseract OCR (TSV word boxes) and a PDF's embedded text layer
(pdftotext -bbox word boxes) for the same page.

For each OCR word the text-layer words at the same position are looked up. A real OCR word is kept.
An OCR non-word is replaced by the text layer's reading only when that reading is a real word, so
nothing is invented: every output word was read off the page by one of two independent readers.
Figures are never chosen silently: when the two readers disagree on a number, the choice and both
readings go to the log for checking against the page image.

Usage: fuse.py SCRIPTS_DIR PNG TSV BBOX OUT_TSV OUT_TXT LOG_JSONL PAGE"""
import csv, html, io, json, re, sys
from PIL import Image
sys.path.insert(0, sys.argv[1])
from lexicon import known

png, tsv_in, bbox_in, out_tsv, out_txt, log_path, page = sys.argv[2:9]
page = int(page)
W, H = Image.open(png).size
bb = open(bbox_in, encoding="utf-8").read()
pm = re.search(r'<page width="([\d.]+)" height="([\d.]+)"', bb)
sx, sy = W / float(pm.group(1)), H / float(pm.group(2))
tl = []
for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', bb):
    x0, y0, x1, y1 = (float(m.group(i)) for i in range(1, 5))
    tl.append({"x0": x0 * sx, "y0": y0 * sy, "x1": x1 * sx, "y1": y1 * sy, "t": html.unescape(m.group(5))})

rows = list(csv.DictReader(io.StringIO(open(tsv_in, encoding="utf-8").read()), delimiter="\t", quoting=csv.QUOTE_NONE))
EDGE = re.compile(r"^[^\w]+|[^\w]+$")
_N = r"(?:\$?[1-9]\d{0,2}(?:,\d{3})+|\$?\d+)(?:\.\d+)?%?"
NUM = re.compile(_N + r"(?:-" + _N + r")?|\d+(?:st|nd|rd|th|s|d)|\d{6}[Zz]|\d+°")
def core(s): return EDGE.sub("", s)
def ok_word(s):
    c = core(s)
    if not c or any(ch.isdigit() for ch in c): return False
    if len(c) == 1 and c not in ("a", "A", "I"): return False      # "h" for 4 is not a word here
    return all(known(p) for p in re.split(r"[-'’]", c) if p)
def ok_num(s): return bool(NUM.fullmatch(core(s)))
def clean_num(s):
    # a text-layer reading is taken as a figure only when it is nothing but a figure (no stray marks)
    t = re.sub(r"^[(\[\"'\u201c]+", "", s); t = re.sub(r"[.,;:)\]\"'\u201d]+$", "", t)
    return bool(NUM.fullmatch(t)) or bool(re.fullmatch(r"\d{1,3}/", t))
def digits(s): return re.sub(r"\D", "", s)
SHORT = set("a A I an as at be by in is it of on or to".split())
DTG = re.compile(r"\d{6}[Zz]")
NOISE = re.compile(r"^[|;:.,\u2022\u2018\u2019'`\"~^_\u00ab\u00bb*\u00b0\u00a9\u2122]{1,2}$")   # dashes are punctuation, never noise

def counterpart(r):
    x0, y0 = int(r["left"]), int(r["top"]); x1, y1 = x0 + int(r["width"]), y0 + int(r["height"])
    pad = 6; got = []
    for t in tl:
        ix = max(0, min(x1 + pad, t["x1"]) - max(x0 - pad, t["x0"]))
        iy = max(0, min(y1 + pad, t["y1"]) - max(y0 - pad, t["y0"]))
        area = max(1.0, (t["x1"] - t["x0"]) * (t["y1"] - t["y0"]))
        if ix * iy >= 0.5 * area: got.append(t)
    return sorted(got, key=lambda t: t["x0"])

import os
OVR = {}
if os.environ.get("FUSE_OVERRIDES") and os.path.exists(os.environ["FUSE_OVERRIDES"]):
    OVR = json.load(open(os.environ["FUSE_OVERRIDES"], encoding="utf-8"))
log = open(log_path, "a", encoding="utf-8")
def note(kind, o, t, r, chosen):
    log.write(json.dumps({"page": page, "kind": kind, "ocr": o, "tl": t, "chosen": chosen,
                          "box": [int(r["left"]), int(r["top"]), int(r["width"]), int(r["height"])]}) + "\n")

out_rows, stats = [], {"kept": 0, "from_tl": 0, "dropped": 0, "num_conflict": 0}
SEEN_L = set()
for r in rows:
    if r.get("level") != "5":
        out_rows.append(r); continue
    o = (r.get("text") or "").strip()
    if not o:
        out_rows.append(r); continue
    cps = counterpart(r)
    tj = "".join(t["t"] for t in cps); ts = " ".join(t["t"] for t in cps)
    choice = o
    key = f"{page}:{r['left']}:{r['top']}"
    lkey = f"{page}:L:{r['block_num']}.{r['par_num']}.{r['line_num']}"
    if lkey in OVR:
        choice = OVR[lkey] if lkey not in SEEN_L else ""; SEEN_L.add(lkey); note("override", o, tj, r, choice)
    elif key in OVR:
        choice = OVR[key]; note("override", o, tj, r, choice)
    elif int(r["height"]) < 14 and len(re.findall(r"[A-Za-z0-9]", o)) >= 2:
        choice = ""; stats["dropped"] += 1; note("drop-flat", o, tj, r, "")   # a rule line or smear, not type
    elif int(r["top"]) < 0.06 * H:
        pass                                   # declassification header band: never read aloud
    elif cps and core(o) == core(tj) and core(o):
        pass
    elif not cps:
        if NOISE.match(o): choice = ""; stats["dropped"] += 1; note("drop-noise", o, "", r, "")
        elif any(c.isdigit() for c in o) and not ok_num(o): note("digit-no-counterpart", o, "", r, o)
    elif any(c.isdigit() for c in o + tj):
        od, td = digits(o), digits(tj)
        if od and not td:
            # OCR saw digits where the text layer saw letters: trust the text layer only for a
            # stray one- or two-digit mark standing in for a short word ("improvement 2 must")
            if core(tj) in SHORT and len(core(o)) <= 2 and core(o).isdigit() and not o.endswith("/") \
                    and re.fullmatch(r"[(\[]?[A-Za-z]+[.,;:)\]]?", tj):
                choice = tj; stats["from_tl"] += 1; note("word-from-text-layer", o, tj, r, tj)
            elif not ok_num(o) and not ok_word(o): note("figure-unresolved", o, tj, r, o)
        elif td and not od:
            # text layer saw digits where OCR saw letters ("low" vs "101-7"): keep a real OCR word
            if not ok_word(o):
                if clean_num(tj): choice = tj; stats["from_tl"] += 1; note("figure-from-text-layer", o, tj, r, tj)
                else: note("figure-unresolved", o, tj, r, o)
        elif od == td and (ok_num(o) or ok_word(o) or core(o) == core(tj)): pass
        elif DTG.fullmatch(core(tj)) and digits(core(o))[:6] == digits(core(tj)) and len(core(o)) in (7, 8):
            # date-time group: the trailing Z read as a digit by OCR ("1822107" for "182210Z")
            choice = tj.replace(core(tj), core(tj).upper()); stats["from_tl"] += 1; note("dtg-from-text-layer", o, tj, r, choice)
        elif ok_num(o) and ok_num(tj):
            stats["num_conflict"] += 1; note("number-conflict", o, tj, r, o)
        elif not ok_num(o) and clean_num(tj):
            choice = tj; stats["from_tl"] += 1; note("figure-from-text-layer", o, tj, r, tj)
        elif ok_num(o): pass
        else: note("figure-unresolved", o, tj, r, o)
    elif ok_word(o) and cps and ok_word(tj) and core(o).lower() != core(tj).lower() \
            and core(o).lower().replace("-", "") != core(tj).lower().replace("-", ""):
        note("word-conflict", o, tj, r, o)
    elif not ok_word(o):
        if ok_word(tj): choice = tj
        elif len(cps) > 1 and all(ok_word(t["t"]) for t in cps): choice = ts
        if choice != o: stats["from_tl"] += 1
    if choice == o: stats["kept"] += 1
    r = dict(r); r["text"] = choice
    out_rows.append(r)

ocr_boxes = [(int(r["left"]), int(r["top"]), int(r["left"]) + int(r["width"]), int(r["top"]) + int(r["height"]))
             for r in rows if r.get("level") == "5" and (r.get("text") or "").strip()]
for t in tl:
    c = core(t["t"])
    if len(c) < 3 or not ok_word(t["t"]) or t["y0"] < 0.06 * H: continue
    if not any(min(x1, t["x1"]) - max(x0, t["x0"]) > 0.3 * (t["x1"] - t["x0"]) and min(y1, t["y1"]) - max(y0, t["y0"]) > 0
               for (x0, y0, x1, y1) in ocr_boxes):
        log.write(json.dumps({"page": page, "kind": "tl-only", "ocr": "", "tl": t["t"], "chosen": "",
                              "box": [int(t["x0"]), int(t["y0"]), int(t["x1"] - t["x0"]), int(t["y1"] - t["y0"])]}) + "\n")
with open(out_tsv, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")
    w.writeheader(); [w.writerow(r) for r in out_rows]
# page text: Tesseract's line order, paragraph breaks from geometry. Tesseract often starts a new
# block or paragraph mid-sentence (a short last line, a warped scan) and sometimes runs two
# paragraphs together; the typescript itself separates paragraphs with extra vertical space, and
# single-spaced quotations mark a new paragraph with a first-line indent after a full stop.
import statistics as _st
segs, prev_key = [], None
for r in out_rows:
    if r.get("level") != "5" or not (r.get("text") or "").strip(): continue
    k = (r["block_num"], r["par_num"], r["line_num"])
    if k != prev_key: segs.append({"w": []}); prev_key = k
    segs[-1]["w"].append(r)
for sg in segs:
    ws = [w for w in sg["w"] if int(w["height"]) >= 18] or sg["w"]
    sg["top"] = _st.median(int(w["top"]) for w in ws)
    sg["left"] = min(int(w["left"]) for w in sg["w"])
    sg["text"] = " ".join(w["text"] for w in sg["w"])
steps = [b["top"] - a["top"] for a, b in zip(segs, segs[1:]) if 25 < b["top"] - a["top"] < 85]
pitch = _st.median(steps) if len(steps) >= 5 else 50
lines = []
for i, sg in enumerate(segs):
    if i:
        a = segs[i - 1]; d = sg["top"] - a["top"]
        near = [x["left"] for x in segs[max(0, i - 4):i + 4]]
        indent = sg["left"] - min(near)
        brk = d > 1.5 * pitch or d < -0.5 * pitch \
            or (indent >= 120 and re.search(r"[.:?!][\"'\u201d)]*$", a["text"]) and sg["left"] - a["left"] >= 120)
        if brk: lines.append("")
    lines.append(sg["text"])
open(out_txt, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(json.dumps({"page": page} | stats))
