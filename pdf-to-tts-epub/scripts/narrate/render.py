#!/usr/bin/env python3
"""render.py SCRIPT.json OUTDIR [--budget SECONDS] [--voice am_michael] [--only v01,v02] [--threads N]

Speaks a narration script made by make_script.py. One WAV and one timing log per section. Every finished sentence is kept in
cache/, so a stopped run picks up where it was: run it again until it prints "0 min left". Use --budget where each command has
a time limit. Needs kokoro-onnx, numpy, and beside this file (or in $KOKORO_DIR) kokoro-v1.0.onnx and voices-v1.0.bin.
"""
import argparse, hashlib, json, os, time, wave
import numpy as np
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("script"); ap.add_argument("out"); ap.add_argument("--budget", type=float, default=1e9); ap.add_argument("--voice", default="am_michael"); ap.add_argument("--only"); ap.add_argument("--threads", type=int, default=os.cpu_count() or 2)
a = ap.parse_args(); T0 = time.time(); SR = 24000; HERE = os.environ.get("KOKORO_DIR") or os.path.dirname(os.path.abspath(__file__)); C = os.path.join(a.out, "cache")
os.makedirs(C, exist_ok=True); K = None; left = made = 0; only = set(a.only.split(",")) if a.only else None
def path(v): return os.path.join(C, hashlib.sha1((a.voice + "|" + v).encode()).hexdigest() + ".npy")
def same(name, ev):                                          # is the recording there made from exactly this script, its silences too?
    try: L = json.load(open(f"{a.out}/{name}.json", encoding="utf-8"))
    except (OSError, ValueError): return False
    if [x[2] for x in L] != [v for k, v, x in ev if k == "p"]: return False
    n, i = 0, 0                                              # every phrase must begin where the silences and clips before it say
    for k, v, x in ev:
        if k == "s": n += int(SR * v); continue
        if abs(L[i][0] - n / SR) > .02: return False
        i += 1
        if not os.path.exists(path(v)): return True          # the clips are gone: the sounds are the same, more cannot be told
        n += len(np.load(path(v), mmap_mode="r"))
    return True
for name, ev in json.load(open(a.script, encoding="utf-8")):
    w = f"{a.out}/{name}.wav"
    if (os.path.exists(w) and same(name, ev)) or (only and name not in only): continue
    for k, v, x in ev:
        if k != "p" or os.path.exists(path(v)): continue
        if time.time() - T0 > a.budget: left += len(v); continue
        if K is None:
            import onnxruntime as ort                       # left to itself it may use a single thread, at half the speed
            from kokoro_onnx import Kokoro
            o = ort.SessionOptions(); o.intra_op_num_threads = a.threads; o.inter_op_num_threads = 1
            K = Kokoro.from_session(ort.InferenceSession(os.path.join(HERE, "kokoro-v1.0.onnx"), o, providers=["CPUExecutionProvider"]), os.path.join(HERE, "voices-v1.0.bin"))
        s, _ = K.create(v, voice=a.voice, is_phonemes=True, trim=True)
        top = float(np.abs(s).max()) if len(s) else 0; s = s * (.98 / top) if top > .98 else s      # one phrase in seventy peaks above full level: softer by a hair instead of cut off
        np.save(path(v)[:-4] + ".part.npy", (np.clip(s, -1, 1) * 32767).astype("<i2")); os.replace(path(v)[:-4] + ".part.npy", path(v)); made += len(s)
    if all(k != "p" or os.path.exists(path(v)) for k, v, x in ev):
        A, log, n = [], [], 0
        for k, v, x in ev:
            s = np.zeros(int(SR * v), dtype="<i2") if k == "s" else np.load(path(v))
            if k == "p": log.append([n / SR, x, v])
            A.append(s); n += len(s)
        json.dump(log, open(f"{a.out}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
        with wave.open(w + ".part", "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(np.concatenate(A).tobytes())
        os.replace(w + ".part", w); print("done", name, round(n / SR / 60, 1), "min", flush=True)
print("made", round(made / SR / 60, 1), "min; about", round(left / 860), "min left")
