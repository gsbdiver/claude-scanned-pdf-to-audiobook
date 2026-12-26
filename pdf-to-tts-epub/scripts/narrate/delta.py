#!/usr/bin/env python3
"""delta.py make OLD NEW PATCH      delta.py apply OLD PATCH OUT

Carries a small correction in a large audiobook over a slow line. After repair.py and book.py the new file is nearly the old one with
a few sentences changed, but it is hundreds of megabytes. "make" writes only what is new (a few megabytes); "apply" rebuilds NEW from
the OLD file that is already at the other end and refuses to finish unless every byte is right. Python only, nothing to install.
"""
import hashlib, json, sys, zlib
B = 4096
def make(old, new, out):
    a, b = open(old, "rb").read(), open(new, "rb").read(); ix = {}
    for i in range(0, len(a) - B + 1, B): ix.setdefault(a[i:i + 64], i)                 # one landmark for every 4 KB of the old file
    ops, lit, i, last = [], bytearray(), 0, 0
    def copy(s, n): ops.append([s, n])
    def raw(x):
        if x: ops.append([-1, len(x)]); lit.extend(x)
    start = 0; mv = memoryview(b)
    while i < len(b):
        j = ix.get(b[i:i + 64])
        if j is None: i += 1; continue
        s, t = j, i                                                                     # grow the match both ways
        while t > start and s > 0 and a[s - 1] == b[t - 1]: s -= 1; t -= 1
        n = i - t + 64; step = 1 << 20
        while step:
            while a[s + n:s + n + step] == b[t + n:t + n + step] and s + n + step <= len(a) and t + n + step <= len(b): n += step
            step >>= 1
        if n < 256: i += 1; continue
        raw(b[start:t]); copy(s, n); i = start = t + n
    raw(b[start:]); head = json.dumps({"old": hashlib.sha256(a).hexdigest(), "new": hashlib.sha256(b).hexdigest(), "size": len(b), "ops": ops}).encode(); z = zlib.compress(bytes(lit), 9)
    open(out, "wb").write(b"DLT1" + len(head).to_bytes(4, "big") + head + z); print(len(ops), "pieces,", round((len(head) + len(z)) / 1e6, 2), "MB instead of", round(len(b) / 1e6), "MB")
def apply(old, patch, out):
    p = open(patch, "rb").read(); assert p[:4] == b"DLT1", "not a patch file"; n = int.from_bytes(p[4:8], "big"); h = json.loads(p[8:8 + n]); lit = zlib.decompress(p[8 + n:]); a = open(old, "rb").read()
    if hashlib.sha256(a).hexdigest() != h["old"]: sys.exit("the old file is not the one this patch was made for")
    r, k = [], 0
    for s, n in h["ops"]:
        if s < 0: r.append(lit[k:k + n]); k += n
        else: r.append(a[s:s + n])
    b = b"".join(r)
    if hashlib.sha256(b).hexdigest() != h["new"]: sys.exit("the result is wrong; nothing written")
    open(out, "wb").write(b); print("written:", len(b), "bytes, every byte checked")
if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("make", "apply"): sys.exit(__doc__)
    (make if sys.argv[1] == "make" else apply)(*sys.argv[2:])
