#!/usr/bin/env python3
"""repair.py PLAN.json SCRIPT.json PARTS_DIR TIMES_DIR CACHE_DIR OUT_DIR

Puts re-recorded sentences into finished parts and leaves every other second of them as it was (nothing is encoded twice).
For when the text or say.py changed after a part was packed and its WAV files are gone:
  1. make_script.py again            -> SCRIPT.json with the corrected sentences
  2. render.py                       -> the changed sentences are in CACHE_DIR (its cache/ folder)
  3. repair.py                       -> corrected parts and corrected timing logs in OUT_DIR
TIMES_DIR holds the timing log of each section as it was recorded (NAME.json, written by render.py). A part with nothing to
change is not written. Needs ffmpeg and numpy. Listen the result back (listen_back.py) before you hand it over.
"""
import argparse, difflib, hashlib, json, os, subprocess, tempfile
import numpy as np
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for n in ("plan", "script", "parts", "times", "cache", "out"): ap.add_argument(n)
ap.add_argument("--voice", default="am_michael"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
SR, HZ, N, M = 24000, 44100, 1024, .06                      # M: cut this many seconds before a sentence, where it is silent
P = json.load(open(a.plan, encoding="utf-8")); S = dict(json.load(open(a.script, encoding="utf-8")))
def run(*c, data=None): return subprocess.run(c, check=True, input=data if data is not None else b"", stdout=subprocess.PIPE).stdout
def split(b):
    F, i = [], 0
    while i < len(b): n = (b[i+3] & 3) << 11 | b[i+4] << 3 | b[i+5] >> 5; F.append(b[i:i+n]); i += n
    return F
def level(x):                                               # loudness of the speech in x, silence left out
    x = x[:len(x) // 480 * 480].reshape(-1, 480).astype(float); e = np.sqrt((x ** 2).mean(1)); return np.sqrt((e[e > e.max() * .1] ** 2).mean()) if len(e) and e.max() > 0 else 0
def voice(v): return np.load(os.path.join(a.cache, hashlib.sha1((a.voice + "|" + v).encode()).hexdigest() + ".npy")).astype(float)
def encode(x): return split(run("ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", str(HZ), "-c:a", "aac", "-b:a", P.get("rate", "72k"), "-f", "adts", "-", data=np.clip(x, -26000, 26000).astype("<i2").tobytes()))
for name, title, secs in P["parts"]:
    src = f"{a.parts}/{name}.m4a"
    if not os.path.exists(src) or not all(s in S and os.path.exists(f"{a.times}/{s}.json") for s, _ in secs): continue
    T = {s: json.load(open(f"{a.times}/{s}.json", encoding="utf-8")) for s, _ in secs}
    if all([x[2] for x in T[s]] == [e[1] for e in S[s] if e[0] == "p"] for s, _ in secs): print("nothing to change:", name); continue
    F = split(run("ffmpeg", "-v", "error", "-i", src, "-map", "0:a", "-c", "copy", "-f", "adts", "-"))
    first = int(run("ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "packet=pts", "-read_intervals", "%+#1", "-of", "csv=p=0", src).split(b",")[0])
    X = np.frombuffer(run("ffmpeg", "-v", "error", "-i", src, "-map", "0:a", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-"), dtype="<i2")
    C = [(float(c["start_time"]), float(c["end_time"])) for c in json.loads(run("ffprobe", "-v", "error", "-show_chapters", "-of", "json", src))["chapters"]]
    place = lambda t: (t * HZ - first) / N; at = lambda t: min(len(F), max(0, round(place(t))))      # second -> frame of the old file
    out, marks, gains, count = [], [], [], 0
    for q, ((s, x), (c0, c1)) in enumerate(zip(secs, C)):
        old = T[s]; ev = S[s]; ep = [i for i, e in enumerate(ev) if e[0] == "p"]; k0 = len(out); marks.append(k0); log = []
        pos = at(c0) if q else 0; end = at(c1) if q < len(C) - 1 else len(F); cut = lambda i: at(c0 + old[i][0] - M) if i < len(old) else end
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [o[2] for o in old], [ev[i][1] for i in ep], autojunk=False).get_opcodes():
            if tag == "equal":                              # copied as it is; the log only moves
                log += [[round((len(out) - k0 + place(c0 + o[0]) - pos) * N / HZ, 4), ev[k][2], o[2]] for o, k in zip(old[i1:i2], ep[j1:j2])]
                out += F[pos:cut(i2)]; pos = cut(i2); continue
            y = [np.zeros(int(M * SR))]; n = len(y[0])
            for e in ev[ep[j1]:ep[j2] if j2 < len(ep) else None] if j2 > j1 else []:
                if e[0] == "p": log.append([round((len(out) - k0 + 1) * N / HZ + n / SR, 4), e[2], e[1]])
                y.append(voice(e[1]) if e[0] == "p" else np.zeros(int(SR * e[1]))); n += len(y[-1])
            if j2 > j1:                                     # as loud as the sentences it replaces
                y = np.concatenate(y); y = y[:-int(M * SR)] if j2 < len(ep) else y
                was = level(X[int((c0 + old[i1][0]) * SR):int((c0 + old[i2][0] if i2 < len(old) else c1) * SR)]) if i2 > i1 else 0
                g = was / level(y) if was else np.median(gains) if gains else 1.6; gains.append(g); out += encode(y * g); count += j2 - j1
            pos = cut(i2)
        out += F[pos:end]; json.dump(log, open(f"{a.out}/{s}.json", "w", encoding="utf-8"), ensure_ascii=False)
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.aac", "wb").write(b"".join(out)); E = marks[1:] + [len(out)]; ms = lambda k: round(k * N * 1000 / HZ)
        L = [";FFMETADATA1", "title=" + title, "artist=" + P.get("artist", ""), "album=" + P["album"], "genre=Audiobook"]
        for (s, x), b, e in zip(secs, marks, E): L += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={ms(b)}", f"END={ms(e)}", "title=" + x]
        open(d + "/m.txt", "w", encoding="utf-8").write("\n".join(L) + "\n"); dst = f"{a.out}/{name}.m4a"
        run("ffmpeg", "-y", "-v", "error", "-f", "aac", "-i", d + "/a.aac", "-i", d + "/m.txt", "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1", "-c", "copy", "-movflags", "+faststart", "-f", "mp4", d + "/o.m4a")
        os.replace(d + "/o.m4a", dst) if os.stat(d).st_dev == os.stat(a.out).st_dev else open(dst, "wb").write(open(d + "/o.m4a", "rb").read())
    print(name, count, "sentences replaced, gain", " ".join(f"{20 * np.log10(g):.1f}" for g in gains), "dB,", round(len(out) * N / HZ / 60, 1), "min", flush=True)
