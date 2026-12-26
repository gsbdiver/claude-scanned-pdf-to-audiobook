#!/usr/bin/env python3
"""pages_in_book.py CLEAN_DIR OUT_DIR
then: grade_docs.py book.md OUT_DIR --slips "typing slips corrected.txt" --notes | grep -v "slip corrected"

Is every word of every proofread page still in the finished book, after joining and all the finishing scripts? Turns the page files (clean/p-NNN.txt)
into the tagged form of an audit key, so that grade_docs.py compares the whole volume with the book, page by page, and not a sample. What it
lists must be a corrected slip or something done on purpose. Stronger than coverage.py, which only looks for lost pages. 136 pages take two seconds.
A reason written behind an entry of the slips file hides that entry from grade_docs.py: put the reason on a line of its own."""
import glob, os, re, sys
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(src + "/p-*.txt")):
    L = []
    for l in open(f, encoding="utf-8").read().split("\n"):
        l = re.sub(r"^> ", "", re.sub(r">>$", "", re.sub(r"^<<", "", l.strip())))
        if l.startswith("#"): l = "@head " + l.lstrip("# ")
        elif re.match(r"^\.+$", l) or l == "---": l = "@omit " + l
        elif re.match(r"^\[\[(TABLE|END TABLE|SUMMARY)", l) or " | " in l: l = "@table " + l
        elif l.startswith("[[NOTE:"): l = "@note 1 | " + l[7:].rstrip("]")
        L.append(l)
    open(os.path.join(out, os.path.basename(f)), "w", encoding="utf-8").write("\n".join(L))
