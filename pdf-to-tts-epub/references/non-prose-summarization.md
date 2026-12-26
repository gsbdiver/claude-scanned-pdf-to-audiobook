# Summarizing non-prose content for listening

A chart, table, map, or form is meaningless when read aloud token by token. The listener hears "three thousand six hundred
four thousand two hundred four thousand eight hundred" and learns nothing. The fix is to replace each non-prose element with
one or two sentences of prose that convey *what a sighted reader would take away*, and to drop the raw OCR of it entirely.

This is one of the things the reader most wants from this skill. Do it for every table, graph, chart, map, diagram, form
shell, and photo/figure.

## The standard

A good summary is:

- **One or two sentences**, in the document's register, that state what the element is and its main takeaway.
- **Faithful**: it describes only what the source actually shows. It never invents a trend, a number, or a label.
- **Quantified only where the OCR is reliable**: include a figure ("rising from about 3,600 to 4,800") only when you can read
  it confidently; round and hedge ("about", "roughly") rather than imply false precision.
- **Self-contained**: it makes sense to someone who will never see the page.

## How non-prose gets handled in the pipeline

- A page that is *entirely* a table/map/figure usually scores below `GARBLE_THRESH` and is auto-dropped by `ppasm.py` (stage
  4). You then insert the one-sentence summary where that page would have been, via an `EXTRA` rule anchored to the
  surrounding text, or by hand-curating that chapter.
- A table *embedded in* a prose page survives partially as number-soup. Remove it with an `EXTRA` rule that matches from the
  table's heading to a tight end anchor, and replace it with the summary sentence. (Watch failure mode 3: keep the end anchor
  close so the rule cannot eat the whole section.)

## Examples

Table:
> A table compares US and South Vietnamese combat sorties by month from April to June 1965, with US sorties rising from about 3,600 to 4,800 and VNAF sorties roughly flat near 1,200.

Graph:
> A graph shows US troop strength climbing from roughly 10,000 advisers in early 1964 to about 180,000 by the end of 1965.

Map:
> A map of the northern provinces marks the principal bases and the main infiltration routes crossing the border.

Organization chart:
> An organization chart lays out the command relationships, with the field command reporting to the theater command and three subordinate corps commands beneath it.

Form/outline shell:
> The original has an outline shell here, listing items by number with no descriptive text; the items are referenced elsewhere in the document and are omitted.

Photograph:
> A photograph captioned as the signing ceremony shows the delegations seated at a long table.

## When you cannot tell what it showed

If the OCR is too fragmentary to know the figure's content, **flag, do not invent**:

> (The original contains a table of casualty figures by province; it is omitted because the scan is not clear enough to summarize reliably.)

This is honest and still listens cleanly. A fabricated summary ("casualties rose steadily") that the source may not support
is a serious error: the listener has no way to see the page and will take your sentence as fact.

## Hard "never"s

- Never transcribe a column of numbers verbatim.
- Never leave a stranded axis label, legend fragment, or page-corner number.
- Never leave an empty enumerated shell ("(1) (2) (3) (4)").
- Never state a figure you are not confident you read correctly; round, hedge, or omit it.

## Chronologies are the exception

A chronology (dated list of events) is often worth keeping as a real chapter rather than collapsing to one sentence, because
each entry carries content. Hand-curate it from the page images into dated prose entries (see `examples/sample-chronology.md`).
Do not rely on column-mode OCR to reconstruct it; transcribe from the images and never invent or shift a date.
