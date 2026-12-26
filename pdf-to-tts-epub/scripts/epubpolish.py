#!/usr/bin/env python3
"""epubpolish.py SRC.epub DST.epub -- clean OCR text *in place* inside an existing
EPUB, preserving its exact structure (chapters, nav, CSS). Only element text nodes
are touched; tags, <style>, <script>, <head> are left intact."""
import sys, zipfile, re, html
import fix_common
from fuzzfix import fix as ffix
from ppasm import junk_scrub, despace_line, FNREF, LIGATURES

WORD = fix_common.WORD

def polish_text(s):
    if not s.strip(): return s
    s = s.translate(LIGATURES)
    for a, b in getattr(fix_common, "PHRASE", []): s = s.replace(a, b)
    for pat, b in getattr(fix_common, "REGEX", []): s = re.sub(pat, b, s)
    s = re.sub(r"\b[A-Za-z][A-Za-z'\-]*\b", lambda m: WORD.get(m.group(0), m.group(0)), s)
    s = junk_scrub(s)
    s = despace_line(s)
    s = re.sub(r"\b[A-Za-z][A-Za-z']*[A-Za-z]\b", lambda m: ffix(m.group(0)), s)
    for rx, rp in FNREF: s = rx.sub(rp, s)
    return s   # 3.1: source punctuation, including em-dashes, is preserved (no dash rewrite)

def polish_html(t):
    blocks = []
    def stash(m): blocks.append(m.group(0)); return f"\x00{len(blocks)-1}\x00"
    t = re.sub(r"(?is)<(style|script|head)\b.*?</\1>", stash, t)
    # 3.1: decode entities before polishing and re-escape after, so fuzzfix sees "caf\u00e9", not "caf"
    # (3.0 turned caf&#233; into cat&#233;); &, < and > come back escaped, other entities as characters.
    t = re.sub(r">([^<>]+)<",
               lambda m: ">" + html.escape(polish_text(html.unescape(m.group(1))), quote=False) + "<", t)
    t = re.sub(r"\x00(\d+)\x00", lambda m: blocks[int(m.group(1))], t)
    return t

def main():
    src, dst = sys.argv[1], sys.argv[2]
    zin = zipfile.ZipFile(src)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        for n in zin.namelist():
            if n == "mimetype": continue
            d = zin.read(n)
            if n.endswith((".xhtml", ".html", ".htm")):
                d = polish_html(d.decode("utf-8", "replace")).encode("utf-8")
            z.writestr(n, d)
    print("polished", dst)

if __name__ == "__main__":   # 3.1: importable (selftest.py checks polish_html)
    main()
