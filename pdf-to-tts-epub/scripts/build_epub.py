#!/usr/bin/env python3
"""
build_epub.py -- Convert cleaned Markdown into an EPUB 3 file.

Reads a Markdown file produced by clean.py and writes a valid EPUB 3
with one chapter per top-level (##) heading.

Usage:
    python3 build_epub.py --md input.md --out output.epub [--title "..."] [--subtitle "..."]

If --title is not given, the first H1 (# heading) in the Markdown is used.
"""

import argparse
import re
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path


CREATOR = "OCR Pipeline"

CSS = """\
body {
  font-family: Georgia, serif;
  line-height: 1.5;
  margin: 1em;
}
h1 {
  font-size: 1.8em;
  margin-top: 1em;
  margin-bottom: 0.5em;
}
h2 {
  font-size: 1.4em;
  margin-top: 1em;
  margin-bottom: 0.4em;
}
h3 {
  font-size: 1.15em;
  margin-top: 0.8em;
  margin-bottom: 0.3em;
}
h4 {
  font-size: 1.05em;
  margin-top: 0.8em;
  margin-bottom: 0.3em;
}
blockquote {
  margin: 0.6em 0 0.6em 1.2em;
  padding: 0;
}
nav ol {
  list-style: none;
  padding-left: 1em;
}
nav ol ol {
  font-size: 0.95em;
}
p {
  margin: 0.5em 0;
  text-align: justify;
}
em {
  font-style: italic;
}
strong {
  font-weight: bold;
}
hr {
  border: none;
  border-top: 1px solid #ccc;
  margin: 1em 0;
}
"""


def slugify(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = s.strip("-")
    return s[:50] or "chapter"


def inline(p):
    h = escape_xml(p)
    h = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", h)
    h = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", h)
    return h.replace("\n", " ")


def markdown_to_xhtml_paragraphs(md_block):
    """Convert a markdown block into XHTML: paragraphs, ### / #### headings (with ids), > quoted documents, --- rules."""
    out = []
    quoted = False
    n = 0
    for p in re.split(r"\n\s*\n", md_block.strip()):
        p = p.strip()
        if not p:
            continue
        q = p.startswith("> ")
        if q != quoted and p != "---":
            out.append("<blockquote>" if q else "</blockquote>")
            quoted = q
        if q:
            p = re.sub(r"(?m)^> ?", "", p).strip()
        if p == "---":
            out.append("<hr/>")
            continue
        m = re.match(r"^(#{3,4})\s+(.+)$", p)
        if m and not q:
            n += 1
            lv = len(m.group(1))
            out.append(f'<h{lv} id="s{n}">{escape_xml(m.group(2).strip())}</h{lv}>')
            continue
        out.append(f"<p>{inline(p)}</p>")
    if quoted:
        out.append("</blockquote>")
    return "\n".join(out)


def section_list(md_block):
    """[(level, heading, id)] for the ### and #### headings of one chapter, in the order the ids are given."""
    r = []
    for p in re.split(r"\n\s*\n", md_block.strip()):
        m = re.match(r"^(#{3,4})\s+(.+)$", p.strip())
        if m:
            r.append((len(m.group(1)), m.group(2).strip(), f"s{len(r) + 1}"))
    return r


def escape_xml(s):
    return (s.replace("&", "&amp;")
             .replace("<", "&lt;")
             .replace(">", "&gt;")
             .replace('"', "&quot;")
             .replace("'", "&apos;"))


def parse_markdown(md_text):
    """Parse Markdown into (title, subtitle, chapters).

    chapters is a list of (heading, body_markdown) tuples.
    """
    lines = md_text.split("\n")
    title = "Untitled"
    subtitle = ""
    intro_lines = []
    chapters = []
    current_heading = None
    current_body = []

    i = 0
    # H1 title
    while i < len(lines):
        m = re.match(r"^#\s+(.+)$", lines[i])
        if m:
            title = m.group(1).strip()
            i += 1
            break
        i += 1

    # Optional italic subtitle line(s) before --- or first H2
    while i < len(lines):
        ln = lines[i].strip()
        if ln.startswith("## "):
            break
        if ln.startswith("---"):
            i += 1
            continue
        m = re.match(r"^\*(.+)\*$", ln)
        if m:
            if not subtitle:
                subtitle = m.group(1).strip()
            else:
                intro_lines.append(ln)
        else:
            if ln:
                intro_lines.append(ln)
        i += 1

    # Now process chapters (each ## heading)
    while i < len(lines):
        ln = lines[i]
        h2 = re.match(r"^##\s+(.+)$", ln)
        if h2:
            if current_heading is not None:
                chapters.append((current_heading, "\n".join(current_body)))
            current_heading = h2.group(1).strip()
            current_body = []
        else:
            current_body.append(ln)
        i += 1
    if current_heading is not None:
        chapters.append((current_heading, "\n".join(current_body)))

    return title, subtitle, chapters


def build_chapter_xhtml(heading, body_md, chapter_title_for_head=""):
    body_html = markdown_to_xhtml_paragraphs(body_md)
    head_title = chapter_title_for_head or heading
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="en">
<head>
  <title>{escape_xml(head_title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
  <h2>{escape_xml(heading)}</h2>
  {body_html}
</body>
</html>
"""


def build_title_page_xhtml(title, subtitle):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="en">
<head>
  <title>{escape_xml(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
  <h1>{escape_xml(title)}</h1>
  {"<p><em>" + escape_xml(subtitle) + "</em></p>" if subtitle else ""}
</body>
</html>
"""


def build_nav_xhtml(title, chapter_filenames_and_titles, sections=None):
    """sections: {filename: [(level, heading, id)]} -> nested contents."""
    sections = sections or {}

    def nest(fn, S):
        # level 3 entries hold the level 4 entries that follow them
        out, i = [], 0
        while i < len(S):
            lv, h, sid = S[i]
            j = i + 1
            while lv == 3 and j < len(S) and S[j][0] == 4:
                j += 1
            kids = "".join(f'<li><a href="{fn}#{k[2]}">{escape_xml(k[1])}</a></li>' for k in S[i + 1:j])
            out.append(f'<li><a href="{fn}#{sid}">{escape_xml(h)}</a>' + (f"<ol>{kids}</ol>" if kids else "") + "</li>")
            i = j
        return "<ol>" + "".join(out) + "</ol>" if out else ""

    items = "\n".join(
        f'      <li><a href="{fn}">{escape_xml(t)}</a>{nest(fn, sections.get(fn, []))}</li>'
        for fn, t in chapter_filenames_and_titles
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en">
<head>
  <title>{escape_xml(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
  <nav epub:type="toc" id="toc">
    <h2>Table of Contents</h2>
    <ol>
{items}
    </ol>
  </nav>
</body>
</html>
"""


def build_opf(title, subtitle, chapter_files, book_id):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest_items = "\n".join(
        f'    <item id="ch{i}" href="{fn}" media-type="application/xhtml+xml"/>'
        for i, (fn, _) in enumerate(chapter_files)
    )
    spine_items = "\n".join(
        f'    <itemref idref="ch{i}"/>'
        for i, _ in enumerate(chapter_files)
    )
    meta_subtitle = ""
    if subtitle:
        meta_subtitle = f'    <dc:description>{escape_xml(subtitle)}</dc:description>\n'
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="bookid">urn:uuid:{book_id}</dc:identifier>
    <dc:title>{escape_xml(title)}</dc:title>
    <dc:creator>{escape_xml(CREATOR)}</dc:creator>
    <dc:language>en</dc:language>
{meta_subtitle}    <meta property="dcterms:modified">{now}</meta>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="css" href="style.css" media-type="text/css"/>
{manifest_items}
  </manifest>
  <spine>
{spine_items}
  </spine>
</package>
"""


CONTAINER_XML = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--md", required=True, help="Input Markdown file")
    parser.add_argument("--out", required=True, help="Output EPUB file")
    parser.add_argument("--title", help="Override title (default: first H1 in Markdown)")
    parser.add_argument("--subtitle", help="Override subtitle")
    parser.add_argument("--author", help="Author shown by the reading app")
    args = parser.parse_args()

    md_text = Path(args.md).read_text(encoding="utf-8")
    title, subtitle, chapters = parse_markdown(md_text)
    if args.title:
        title = args.title
    if args.subtitle:
        subtitle = args.subtitle
    if args.author:
        global CREATOR
        CREATOR = args.author

    # Build chapter files
    chapter_files = []
    # Title page first
    chapter_files.append(("title-page.xhtml", title))
    # Then one file per H2 chapter
    for i, (heading, body) in enumerate(chapters):
        slug = slugify(heading)
        fn = f"{i+1:02d}-{slug}.xhtml"
        chapter_files.append((fn, heading))

    book_id = str(uuid.uuid4())
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        # mimetype must be first and uncompressed
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", CONTAINER_XML)
        z.writestr("OEBPS/style.css", CSS)
        z.writestr("OEBPS/title-page.xhtml", build_title_page_xhtml(title, subtitle))
        for (fn, heading), (_, body) in zip(chapter_files[1:], chapters):
            z.writestr(f"OEBPS/{fn}", build_chapter_xhtml(heading, body, title))
        sections = {fn: section_list(body) for (fn, _), (_, body) in zip(chapter_files[1:], chapters)}
        z.writestr("OEBPS/nav.xhtml", build_nav_xhtml(title, chapter_files, sections))
        z.writestr("OEBPS/content.opf", build_opf(title, subtitle, chapter_files, book_id))

    size_kb = out_path.stat().st_size / 1024
    print(f"Wrote {out_path} ({size_kb:.1f} KB, {len(chapters)+1} chapters incl. title page)")


if __name__ == "__main__":
    main()
