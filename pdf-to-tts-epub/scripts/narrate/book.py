#!/usr/bin/env python3
"""book.py PLAN.json PARTS_DIR OUT.m4b [--cover COVER.jpg] [--prefix]

Joins the finished parts into one audiobook with every chapter marker, without encoding anything again (seconds, not minutes).
--prefix puts the chapter's roman numeral before its section markers ("IV.B.2 The Clifford Group"), taken from the part title
("Chapter IV, Part 2: ..."), so a long chapter list stays readable. Refuses to run while a part of the plan is missing. A cover (cover.py makes one) needs mutagen.
"""
import argparse, json, os, re, subprocess, sys, tempfile
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("plan"); ap.add_argument("parts"); ap.add_argument("out"); ap.add_argument("--cover"); ap.add_argument("--prefix", action="store_true"); a = ap.parse_args()
P = json.load(open(a.plan, encoding="utf-8")); F = [(f"{a.parts}/{n}.m4a", t) for n, t, s in P["parts"]]; gone = [f for f, _ in F if not os.path.exists(f)]
if gone: sys.exit("parts missing: " + ", ".join(map(os.path.basename, gone)))
run = lambda *c: subprocess.run(c, check=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE).stdout
def count(b):
    n = i = 0
    while i < len(b): i += (b[i+3] & 3) << 11 | b[i+4] << 3 | b[i+5] >> 5; n += 1
    return n
with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(a.out))) as d:
    pos = 0; L = [";FFMETADATA1", "title=" + P["album"], "album=" + P["album"], "artist=" + P.get("artist", ""), "genre=Audiobook"]
    with open(d + "/a.aac", "wb") as w:
        for f, t in F:
            b = run("ffmpeg", "-v", "error", "-i", f, "-map", "0:a", "-c", "copy", "-f", "adts", "-"); w.write(b); n = count(b) * 1024 / 44100
            C = json.loads(run("ffprobe", "-v", "error", "-show_chapters", "-of", "json", f))["chapters"]; r = re.match(r"Chapter ([IVXL]+)\b", t)
            for i, c in enumerate(C):
                x = c["tags"]["title"]; x = f"{r[1]}.{x}" if a.prefix and r and re.match(r"[A-Z]\.(?:\d| )", x) and not x.startswith(r[1] + ". ") else x
                e = pos + float(c["end_time"]) if i < len(C) - 1 else pos + n
                L += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={round((pos + float(c['start_time'])) * 1000)}", f"END={round(e * 1000)}", "title=" + re.sub(r"([=;#\\])", r"\\\1", x)]
            pos += n
    open(d + "/m.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
    run("ffmpeg", "-y", "-v", "error", "-f", "aac", "-i", d + "/a.aac", "-i", d + "/m.txt", "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1", "-c:a", "copy", "-movflags", "+faststart", "-f", "mp4", d + "/o.m4b")
    if a.cover:                                             # ffmpeg can add a picture too, but takes gigabytes of memory to do it
        from mutagen.mp4 import MP4, MP4Cover
        m = MP4(d + "/o.m4b"); m["covr"] = [MP4Cover(open(a.cover, "rb").read(), MP4Cover.FORMAT_JPEG)]; m["stik"] = [2]; m.save()
    os.replace(d + "/o.m4b", a.out)
print(os.path.basename(a.out), "{} h {:02d} min,".format(*divmod(round(pos / 60), 60)), sum(1 for x in L if x == "[CHAPTER]"), "chapters,", round(os.path.getsize(a.out) / 1e6), "MB")
