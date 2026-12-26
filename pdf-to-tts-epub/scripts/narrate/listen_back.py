#!/usr/bin/env python3
"""listen_back.py AUDIO.m4a LOG1.json LOG2.json ... [--all] [--changed OLD_LOG_DIR] [--heard FILE] -> writes the recording back down and compares it.

LOGn.json are the timing logs of the sections in the file, in order (render.py and repair.py write them). It prints what may be a
real fault and hides plain spelling differences (--all shows them too):
  TWICE   a word heard twice in a row that the text has once. Treat it as real: a sound put on the wrong word says that word
          twice and swallows its neighbour ("the GVN GVN in disarray" for "the GVN is in disarray").
  NUMBER  the figures differ.
  LOST / ADDED / OTHER   words missing, extra, or unlike the text.
Look at every TWICE, NUMBER and LOST line; fix the cause (say.py, sentences.py), never only the sentence.
--changed DIR: check only the sentences that are not in the older logs, for a quick check after repair.py.
--heard FILE: keep the transcription in FILE and use it next time, so the comparison can be repeated in a second (the model is not even loaded).
LB_THREADS=1 in the environment keeps the listener to one core beside a voice that is still recording.
Needs sherpa-onnx, jiwer, soundfile, num2words, ffmpeg, and the Parakeet TDT 0.6b v2 int8 model folder
(sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8, from the sherpa-onnx releases) in $PARAKEET_DIR or beside this file.
"""
import argparse, json, os, re, subprocess, tempfile
from difflib import SequenceMatcher
import jiwer, sherpa_onnx, soundfile as sf
from plain_words import nrm
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("audio"); ap.add_argument("logs", nargs="+"); ap.add_argument("--all", action="store_true"); ap.add_argument("--changed"); ap.add_argument("--heard"); A = ap.parse_args()
heard = json.load(open(A.heard, encoding="utf-8")) if A.heard and os.path.exists(A.heard) else {}
D = os.environ.get("PARAKEET_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")
R = None
def listener():                                             # loaded only when something is still to be heard, so the comparison can be repeated in seconds
    global R
    if R is None: R = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D + "/encoder.int8.onnx", decoder=D + "/decoder.int8.onnx", joiner=D + "/joiner.int8.onnx", tokens=D + "/tokens.txt", num_threads=int(os.environ.get("LB_THREADS", os.cpu_count() or 2)), model_type="nemo_transducer")
    return R
with tempfile.TemporaryDirectory() as d:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", A.audio, "-ar", "16000", "-ac", "1", d + "/a.wav"], check=True, stdin=subprocess.DEVNULL); a, sr = sf.read(d + "/a.wav", dtype="float32")
ch = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_chapters", "-of", "json", A.audio], capture_output=True, text=True).stdout)["chapters"]; E = N = 0; seen = {}
def kind(x, y, r, h, q):                                    # what sort of difference is it?
    X, Y = "".join(x), "".join(y); near = h[max(0, q.hyp_start_idx - 1):q.hyp_end_idx + 1]; text = r[max(0, q.ref_start_idx - 2):q.ref_end_idx + 2]
    if any(p == s and len(p) > 1 and not any(m == n == p for m, n in zip(text, text[1:])) for p, s in zip(near, near[1:])): return "TWICE"
    if X == Y or X.replace("o", "0") == Y.replace("o", "0"): return ""      # "430 zulu" heard as "43 ozulu"
    if re.search(r"\d", X + Y): return "NUMBER"
    before = r[q.ref_start_idx - 1] if q.ref_start_idx else ""
    if not y and before and any(SequenceMatcher(None, before + X, m).ratio() >= .6 for m in near if m not in text): return "spelling"      # two words heard as one
    if (not y and any(m != X and m.endswith(X) for m in near)) or (len(X) == 1 and len(Y) <= 4): return "spelling"      # "buildup", "airstrikes"; "C." heard as "see"
    if SequenceMatcher(None, X, Y).ratio() >= .5: return "spelling"
    return "LOST" if not y else "ADDED" if not x else "OTHER"
for c, lf in zip(ch, A.logs):
    log = json.load(open(lf, encoding="utf-8")); o0 = float(c["start_time"]); st = [o0 + x[0] for x in log] + [float(c["end_time"])]; tx = [x[1] for x in log]; i = e = w = 0
    old = {x[2] for x in json.load(open(os.path.join(A.changed, os.path.basename(lf)), encoding="utf-8"))} if A.changed else None
    while i < len(log):
        j = i + 1
        if old is not None:                                 # a changed sentence, with the ones beside it
            while j < len(log) and tx[j] == "": j += 1
            if all(x[2] in old for x in log[i:j]): i = j; continue
        else:
            while j < len(log) and (st[j + 1] - st[i] < 27 or tx[j] == ""): j += 1
        key = f"{st[i]:.2f}-{st[j]:.2f}"
        if key not in heard:
            s = listener().create_stream(); s.accept_waveform(16000, a[int(st[i] * 16000):int(st[j] * 16000)]); R.decode_stream(s); heard[key] = s.result.text
        ref, hyp = nrm(" ".join(tx[i:j])), nrm(heard[key]); o = jiwer.process_words(ref, hyp) if ref else None; r, h = ref.split(), hyp.split()
        for q in o.alignments[0] if o else []:
            x, y = r[q.ref_start_idx:q.ref_end_idx], h[q.hyp_start_idx:q.hyp_end_idx]
            if q.type == "equal": continue
            k = kind(x, y, r, h, q)
            if k: seen[k] = seen.get(k, 0) + 1
            if k and (A.all or k != "spelling"): print(f"  {k:8} {int(st[i] // 60)}:{int(st[i] % 60):02d} [{' '.join(r[max(0, q.ref_start_idx - 2):q.ref_start_idx])} _ {' '.join(r[q.ref_end_idx:q.ref_end_idx + 2])}] text {' '.join(x)!r}, heard {' '.join(y)!r}")
        if o: e += o.substitutions + o.deletions + o.insertions; w += len(r)
        i = j
    E += e; N += w; print(os.path.basename(lf), e, "of", w, "words differ", flush=True)
    if A.heard: json.dump(heard, open(A.heard, "w", encoding="utf-8"), ensure_ascii=False)
print(f"{os.path.basename(A.audio)}: {E} of {N} ({100 * E / max(N, 1):.1f}%);", ", ".join(f"{v} {k}" for k, v in sorted(seen.items())) or "nothing to look at")
