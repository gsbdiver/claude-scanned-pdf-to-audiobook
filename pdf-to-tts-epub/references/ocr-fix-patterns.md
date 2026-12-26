# OCR fix patterns and where each fix belongs

There are four places a correction can live. Putting a fix in the right place keeps the pipeline general, reproducible, and
safe (it can never alter a correctly spelled word).

## 1. `fuzzfix.py` - systematic single-character confusions (automatic, generic)

`fuzzfix.py` repairs the recurring ways a scanner mis-renders one character as another. For an unknown token it tries each
confusion and keeps the result **only if exactly one candidate is a real dictionary word.** Ambiguous -> unchanged. This is
why it cannot hallucinate. Since 3.1 it skips tokens that start with a capital, so it cannot rewrite a name; a misspelled
capitalized word goes in the per-document fix module.

The confusion set `CONF` currently includes:

```
e<->a   n<->m   e<->o   i<->l   c<->e   u<->n   t<->f   h<->b   g<->s   r->t
rn->m   m->rn   v->w    ii->n   cl->d   d->cl   li->h   nn->m   v<->p   t<->l
# typewriter/text-layer "w" digitized as a vee-pair:
vl->w   vr->w   vT->w   lv->w   rv->w   vv->w   vm->wn
ii->u   ru->m   iu->m   ru->n
```

The dominant confusion differs by scan. On one batch `a<->e` dominated ("militery"->"military"); on another the "w"-family
("vrar"->"war"). If you see a new systematic one-character confusion repeated across a document, **add the pair to `CONF`**;
it then helps every document and never needs per-document listing.

Do not add multi-character misspellings here (those are not single-position swaps). Those go in `fix_common.py` or a
per-document module.

## 2. `fix_common.py` - universal multi-character misspellings and line-break rejoins (generic)

For OCR errors that are not single-character swaps but occur across many documents:

- `WORD`: exact non-word -> correct word, `\b`-anchored and keyed only on non-dictionary tokens, so a real word is never
  altered. Examples: `goverment->government`, `tbe->the`, `atthe->at the`, `selfdetermination->self-determination`.
- `REGEX`: rejoin a word the scanner split across a line break, allowing the break to be a hyphen, dot, space, or stray
  quote. Examples: `organi[-_.\s'’]+zation -> organization`, `govern[...]ment -> government`.

Keep this file genuinely generic. Proper nouns and document-specific garbles do **not** belong here.

## 3. Per-document `fix_<id>.py` - this document's names and recurring garbles

Same shape as `fix_common.py` (`WORD`/`PHRASE`/`REGEX`), but scoped to one document: misspelled proper nouns, place names,
and recurring document-specific garbles. Pass it as the 5th argument to `build_doc.sh`. This is also where `EXTRA`-style
text surgery can live if you prefer to keep it out of `spec.py`.

## 4. `spec.py` `EXTRA` - structural surgery for this document

Regex `(pattern, replacement)` pairs applied during assembly: re-splitting a heading that merged into a paragraph, folding a
quoted enumeration back into prose, deleting a table block and inserting its summary sentence. These are about *structure and
layout*, not spelling. The source author's punctuation (including em-dashes) is preserved as-is; do not add rules that
rewrite it.

## What the assembler strips automatically (you rarely touch these)

`ppasm.py` already removes, generically: classification/declassification lines and project-number stamps, lone page numbers
(Roman or Arabic), slash-style footnote references in prose (`23/`, ` a/ `), and garbage-shaped
lowercase tokens and lines (see fast-route.md stage 4). It never scrubs a token containing a digit, a capitalized token, or a
join of real words. A bare footnote number (` 147` at a paragraph end, `.23` glued to a period) is not removed, because a
page reference or a count can look the same; the proofread gate lists it under "Bare footnote markers", and you strip
that document's markers with an `EXTRA` rule. Running heads are not removed automatically either; strip a document's
running head, and any unusual stamp the generic rules miss, with an `EXTRA` rule.

## Digits are never auto-corrected

Scanners confuse digits with letters (O/0, l/1, S/5, B/8, h/4, and Z/2 in date-time groups, so 220743Z can come out as
2207432). No generic pass touches digits, by design: a wrong figure read aloud as fact is the worst failure. Since 3.1 the
assembler keeps every digit-bearing token as scanned, so on a rough scan check figures against the page image and flag an
unclear one "(original figure unclear)". The proofread gate's "Figures to verify" advisory lists the usual corruption
shapes (184,3O0, 1,ooo, l965, 4;503, 19305); a misread that still looks like a number (184,360 for 184,300) only the page
image can catch. Change a digit only in an identifier or marker (a cable number, or a footnote
marker OCR'd as letters such as `ho/` for `40/`), only after checking the page, and only with a per-document `EXTRA` rule
that deletes or rewrites that exact form.

## Quick decision guide

- One wrong letter, and the right word is unambiguous? -> it should be (or become) a `fuzzfix` `CONF` pair.
- A misspelling seen in many documents? -> `fix_common.py` `WORD`.
- A split-across-the-line word? -> `fix_common.py` `REGEX`.
- A proper noun or this-document-only garble? -> per-document `fix_<id>.py`.
- A merged heading, a promoted list item, a table to summarize? -> `spec.py` `EXTRA`.
- A classification stamp / page number / footnote ref? -> already handled; only special cases go in `EXTRA`.
