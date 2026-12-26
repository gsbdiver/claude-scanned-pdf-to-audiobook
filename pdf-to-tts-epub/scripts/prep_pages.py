#!/usr/bin/env python3
"""prep_pages.py PDF WORKSPACE [--pages 7-86,97-143] [--budget 160] [--jobs 2]

Gets a scanned PDF ready for page-by-page proofreading. For each page it writes, under WORKSPACE:
  png/p-NNN.png     300 dpi grey page image
  tsv/p-NNN.tsv     Tesseract words with their boxes (first machine reading)
  bbox/p-NNN.html   the PDF's own text layer with boxes (second machine reading; empty if there is none)
  layer/p-NNN.txt   the text layer as plain text
  draft/p-NNN.txt   the two readings fused: a non-word in one is replaced by a real word from the other
  img/pNNNa.jpg, pNNNb.jpg   top and bottom half of the page, 1500 px wide, overlapping by a few lines
  level/p-NNN.png   only for paper that is not white: the same page with its background evened out, for the machine
A PDF without a text layer gets its second reading from Tesseract too, on an enlarged picture and with another idea of the layout.
Resumable: finished pages are skipped, and it stops starting new pages when the budget (seconds) is used up.
"""
import argparse, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageFilter
HERE = Path(__file__).resolve().parent

def ranges(s):
    for part in s.split(","):
        a, _, b = part.partition("-")
        yield from range(int(a), int(b or a) + 1)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("pdf"); ap.add_argument("ws"); ap.add_argument("--pages"); ap.add_argument("--budget", type=float, default=160); ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
a = ap.parse_args(); W = Path(a.ws); T0 = time.time()
for d in ("png", "tsv", "bbox", "layer", "draft", "img", "fused", "level"): (W / d).mkdir(parents=True, exist_ok=True)
n = int(re.search(r"^Pages:\s+(\d+)", subprocess.run(["pdfinfo", a.pdf], capture_output=True, text=True).stdout, re.M)[1])
pages = [p for p in (ranges(a.pages) if a.pages else range(1, n + 1)) if 1 <= p <= n]

def level(png, out):
    """Old brown paper, a grey photograph, the shadow of a spine: Tesseract takes them for a picture and reads next to nothing. Evens out the
    background for the machine and says whether that was needed. The page image itself stays as it is: it is the authority."""
    import numpy as np
    im = Image.open(png).convert("L"); w, h = im.size
    s = im.resize((max(1, w // 8), max(1, h // 8)), Image.BOX).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MedianFilter(11)); b = np.asarray(s, dtype=np.float32)
    if np.percentile(b, 50) > 205 and np.percentile(b, 15) > 185: return False
    n = np.asarray(im, dtype=np.float32) / np.maximum(np.asarray(s.resize((w, h), Image.BILINEAR), dtype=np.float32), 1) * 255
    lo, hi = np.percentile(n, .5), np.percentile(n, 60)
    Image.fromarray(np.clip((n - lo) / max(hi - lo, 1) * 255, 0, 255).astype("uint8")).save(out); return True

def second(src, html):
    """a second reading where the PDF has none: the page enlarged by half, read as one column of text; written in the form of pdftotext -bbox"""
    im = Image.open(src).convert("L"); w, h = im.width * 3 // 2, im.height * 3 // 2; big = html.with_suffix(".big.png"); im.resize((w, h), Image.LANCZOS).save(big)
    t = subprocess.run(["tesseract", str(big), "-", "--psm", "4", "-l", "eng", "tsv"], env=dict(os.environ, OMP_THREAD_LIMIT="1"), capture_output=True, text=True).stdout; big.unlink()
    R = [c for c in (l.split("\t") for l in t.split("\n")[1:]) if len(c) > 11 and c[11].strip() and float(c[10]) >= 0]
    esc = lambda x: x.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    html.write_text(f'<page width="{w}" height="{h}">\n' + "".join(f'<word xMin="{int(c[6])}" yMin="{int(c[7])}" xMax="{int(c[6]) + int(c[8])}" yMax="{int(c[7]) + int(c[9])}">{esc(c[11])}</word>\n' for c in R) + "</page>\n", encoding="utf-8")

def clear(tsv): return sum(1 for c in (l.split("\t") for l in tsv.read_text(encoding="utf-8", errors="ignore").split("\n")[1:]) if len(c) > 11 and re.fullmatch(r"\W*[A-Za-z]{3,}\W*", c[11]) and float(c[10]) >= 60)

STAMP = re.compile(r"(?i)declassified|unclassified|top ?secret|^\W*(?:secret|confidential|sensitive)\W*$|downgraded|authority|executive order|\bn[nw]d\b|digitized|google|generated (?:for|on)")
def edges(tsv, w, h):
    """how far the print really goes: the outermost lines with three clear words, stamps not counted (a scan cut close to the text has no margins)"""
    L = {}
    for c in (l.split("\t") for l in tsv.read_text(encoding="utf-8", errors="ignore").split("\n")[1:]):
        if len(c) > 11 and re.fullmatch(r"\W*[A-Za-z][A-Za-z'’-]{2,}\W*", c[11]) and float(c[10]) >= 60: L.setdefault((c[2], c[3], c[4]), []).append((int(c[6]), int(c[7]), int(c[6]) + int(c[8]), int(c[7]) + int(c[9]), c[11]))
    B = [x for v in L.values() if len(v) > 2 and not STAMP.search(" ".join(x[4] for x in v)) for x in v]
    return (min(x[0] for x in B) / w, min(x[1] for x in B) / h, max(x[2] for x in B) / w, max(x[3] for x in B) / h) if B else (1, 1, 0, 0)

def one(p):
    k = f"p-{p:03d}"
    if (W / "img" / f"p{p:03d}b.jpg").exists() and (W / "draft" / f"{k}.txt").exists(): return "done"
    if time.time() - T0 > a.budget: return "left"
    png = W / "png" / f"{k}.png"
    if not png.exists():
        tmp = W / "png" / f"tmp{p}"
        subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", "300", "-gray", "-png", a.pdf, str(tmp)], check=True)
        next((W / "png").glob(f"tmp{p}-*.png")).rename(png)
    lev = W / "level" / f"{k}.png"; dark = lev.exists() or level(png, lev); src = png; T = W / "tsv" / f"{k}.tsv"
    if not T.exists():
        env = dict(os.environ, OMP_THREAD_LIMIT="1")
        read = lambda f, out: subprocess.run(["tesseract", str(f), str(out), "--psm", "1", "-l", "eng", "tsv"], check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        read(png, W / "tsv" / k)
        if dark:                            # both ways, and the one with more clear words counts
            read(lev, W / "level" / k); E = W / "level" / f"{k}.tsv"
            if clear(E) > 1.03 * clear(T): T.write_bytes(E.read_bytes()); src = lev
            E.unlink()
    subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-bbox", a.pdf, str(W / "bbox" / f"{k}.html")], check=True)
    subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-layout", a.pdf, str(W / "layer" / f"{k}.txt")], check=True)
    B = W / "bbox" / f"{k}.html"
    if B.read_text(encoding="utf-8", errors="ignore").count("<word") < 5: second(src, B)
    r = subprocess.run([sys.executable, str(HERE / "fuse.py"), str(HERE), str(png), str(W / "tsv" / f"{k}.tsv"), str(W / "bbox" / f"{k}.html"),
                        str(W / "fused" / f"{k}.tsv"), str(W / "draft" / f"{k}.txt"), str(W / "fuse.log"), str(p)], capture_output=True, text=True)
    if r.returncode:                       # a blank page has no words to fuse
        (W / "draft" / f"{k}.txt").write_text("")
    # On a nearly empty page Tesseract's page analysis can find nothing at all. If the PDF's own text layer holds clearly
    # more words than the draft, read the page again as one block, and if that fails too give the proofreader the text layer.
    cnt = lambda f: len(re.findall(r"[A-Za-z]{2,}", f.read_text(encoding="utf-8", errors="ignore"))) if f.exists() else 0
    D, Y = W / "draft" / f"{k}.txt", W / "layer" / f"{k}.txt"
    if cnt(Y) > 16 and cnt(D) < 0.6 * cnt(Y) and not getattr(one, "again", {}).get(p):
        one.again = {**getattr(one, "again", {}), p: 1}
        subprocess.run(["tesseract", str(src), str(W / "tsv" / f"{k}"), "--psm", "6", "-l", "eng", "tsv"], check=True, env=dict(os.environ, OMP_THREAD_LIMIT="1"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([sys.executable, str(HERE / "fuse.py"), str(HERE), str(png), str(W / "tsv" / f"{k}.tsv"), str(W / "bbox" / f"{k}.html"),
                        str(W / "fused" / f"{k}.tsv"), str(D), str(W / "fuse.log"), str(p)], capture_output=True, text=True)
        if cnt(D) < 0.6 * cnt(Y): D.write_text("[the text layer, because Tesseract read next to nothing on this page]\n" + Y.read_text(encoding="utf-8", errors="ignore"), encoding="utf-8")
    im = Image.open(png).convert("L"); w, h = im.size
    if dark:                                # the proofreader's picture: the page as it is, only the greys pulled apart
        H = im.histogram(); n, c, at = sum(H), 0, {}
        for v, x in enumerate(H):
            c += x
            for q in (.01, .5):
                if q not in at and c >= q * n: at[q] = v
        lo, hi = at[.01], max(at[.5] + 10, at[.01] + 30); im = im.point([max(0, min(255, (v - lo) * 235 // (hi - lo))) for v in range(256)])
    # Wide margins make the type small in the picture: cut up to 13 percent on the left and 7.5 on the right, but never into a word the machine saw.
    X = [(int(c[6]), int(c[6]) + int(c[8])) for c in (l.split("\t") for l in (W / "tsv" / f"{k}.tsv").read_text(encoding="utf-8", errors="ignore").split("\n")[1:]) if len(c) > 11 and re.search(r"\w", c[11])]
    x0 = max(.05, min(.13, min(x[0] for x in X) / w - .02)) if len(X) > 40 else .05
    x1 = min(.97, max(.925, max(x[1] for x in X) / w + .02)) if len(X) > 40 else .97
    e = edges(W / "tsv" / f"{k}.tsv", w, h); x0 = max(0, min(x0, e[0] - .012)); x1 = min(1, max(x1, e[2] + .012)); top = max(0, min(.055, e[1] - .01)); end = min(1, max(.965, e[3] + .01))
    for half, (y0, y1) in (("a", (top, .525)), ("b", (.485, end))):
        c = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))
        c.resize((1500, int(c.height * 1500 / c.width)), Image.LANCZOS).save(W / "img" / f"p{p:03d}{half}.jpg", quality=82)
    return "done"

with ThreadPoolExecutor(a.jobs) as ex: res = list(ex.map(one, pages))
print(f"{res.count('done')} of {len(pages)} pages ready; {res.count('left')} left" + (" (run again)" if "left" in res else ""))
