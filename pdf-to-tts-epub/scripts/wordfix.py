#!/usr/bin/env python3
"""wordfix.py MD FIXMODULE -- deterministic OCR-spelling repair stage.

Applies, in order: PHRASE (literal substring), REGEX (re.sub), WORD (whole-word,
\\b-anchored, case-sensitive). WORD keys are all non-dictionary tokens, so the
\\b anchor guarantees a real word can never be altered. Reproducible: re-running
the pipeline reproduces the same output (no hand-editing of the markdown)."""
import re, sys, importlib.util

def load(path):
    spec = importlib.util.spec_from_file_location("fixmod", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

md, fixpath = sys.argv[1], sys.argv[2]
m = load(fixpath)
t = open(md, encoding="utf-8").read()
for old, new in getattr(m, "PHRASE", []):
    t = t.replace(old, new)
for pat, new in getattr(m, "REGEX", []):
    t = re.sub(pat, new, t)
for k, v in getattr(m, "WORD", {}).items():
    t = re.sub(r"\b" + re.escape(k) + r"\b", v, t)
open(md, "w", encoding="utf-8").write(t)
