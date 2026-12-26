#!/usr/bin/env python3
"""plain_caps.py IN.md OUT.md LOG.txt -- names a typist put in capitals only to make them stand out (PRESIDENT JOHNSON, U THANT) read
better in ordinary case: a speech engine may spell short ones out letter by letter. Acronyms and the part titles (## ) stay.
Nothing but the case of letters may change: the script stops if it would."""
import collections, re, sys
KEEP = set("AFP ASA CBS DMZ DRV GVN ICC LBJ MENA MP NCNA NFLSV NLF NLFSV NVA NVN SEATO SVN TASS TV UAR UK UN UNGA US USSR VNA II III IV VI VII OSD CIA PM".split())
SMALL = set("AND FOR OF THE TO ON IN".split()); seen = collections.Counter()
def word(m):
    w = m[0]; b = re.sub(r"'S?$", "", w)
    if w in KEEP or b in KEEP or all(p in KEEP for p in b.split("-")): return w
    before = m.string[:m.start()].rstrip(); start = not before or bool(re.search(r"[.:!?]$", before))
    if w in SMALL and not start: new = w.lower()
    elif w == "DE" and re.match(r" GAULLE", m.string[m.end():]) and not start: new = "de"
    else: new = "-".join(p[0] + p[1:].lower() for p in w.split("-"))
    seen[(w, new)] += 1; return new
out = []
for line in open(sys.argv[1], encoding="utf-8").read().split("\n"):
    if not line.startswith(("# ", "## ")): line2 = re.sub(r"(?<![A-Za-z.&])[A-Z]{2,}(?:[-'][A-Z]+)*'?(?![A-Za-z])", word, line)
    else: line2 = line
    if line2.lower() != line.lower(): sys.exit("letters changed: " + line[:80])
    out.append(line2)
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out))
open(sys.argv[3], "w", encoding="utf-8").write("\n".join(f"{a} -> {b} ({n})" for (a, b), n in sorted(seen.items())) + "\n")
print(sum(seen.values()), "words put in ordinary case,", len(seen), "different")
