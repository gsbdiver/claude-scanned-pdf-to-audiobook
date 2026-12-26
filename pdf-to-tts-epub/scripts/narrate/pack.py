#!/usr/bin/env python3
"""pack.py PLAN.json WAV_DIR OUT_DIR

Packs finished sections into phone-sized .m4a parts with chapter markers and even loudness (-18 LUFS, mono AAC).
PLAN.json: {"album": "...", "artist": "...", "parts": [["File name", "Part title", [["v01", "Chapter marker"], ...]], ...],
            "rate": "72k"}      72k when left out. Where a file may not be larger than 400 MB: 64k from 12 hours and a half, 52k for 17 hours. For a voice it makes no difference one can hear.
Parts already in OUT_DIR, and parts whose sections are not all recorded yet, are skipped, so it can be run again and again.
book.py joins the finished parts into one audiobook. Needs ffmpeg.
"""
import argparse, json, os, shutil, subprocess, tempfile, wave
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("plan"); ap.add_argument("wav"); ap.add_argument("out"); a = ap.parse_args()
P = json.load(open(a.plan, encoding="utf-8")); os.makedirs(a.out, exist_ok=True)
def pack(dst, title, secs):
    with tempfile.TemporaryDirectory() as d:
        t = 0; M = [";FFMETADATA1", "title=" + title, "artist=" + P.get("artist", ""), "album=" + P["album"], "genre=Audiobook"]
        with open(d + "/l.txt", "w") as f: f.writelines(f"file '{os.path.abspath(a.wav)}/{s}.wav'\n" for s, _ in secs)
        for s, x in secs:
            w = wave.open(f"{a.wav}/{s}.wav"); n = int(w.getnframes() * 1000 / w.getframerate()); M += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={t}", f"END={t + n}", "title=" + x]; t += n
        open(d + "/m.txt", "w", encoding="utf-8").write("\n".join(M) + "\n"); tmp = d + "/o.m4a"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-i", d + "/m.txt", "-map_metadata", "1", "-map_chapters", "1", "-map", "0:a", "-af", "loudnorm=I=-18:TP=-2:LRA=9",
                        "-ar", "44100", "-ac", "1", "-c:a", "aac", "-b:a", P.get("rate", "72k"), "-movflags", "+faststart", "-f", "mp4", tmp], check=True, stdin=subprocess.DEVNULL)
        shutil.copyfile(tmp, dst + ".part"); os.replace(dst + ".part", dst); print(os.path.basename(dst), round(t / 60000, 1), "min", flush=True)
have = lambda S: all(os.path.exists(f"{a.wav}/{s}.wav") for s, _ in S)
for name, title, secs in P["parts"]:
    dst = f"{a.out}/{name}.m4a"
    if not os.path.exists(dst) and have(secs): pack(dst, title, secs)
