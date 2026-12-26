# The measured grade

The spelling gate cannot tell a good conversion from a bad one. The June 2026 copy of Pentagon Papers IV.C.7.b scored A- on it
(0.47% unknown words) while 13 words in every 1,000 were wrong or missing, among them "1967" in the first sentence, because a dropped
number or a real-but-wrong word is invisible to a dictionary. So the grade is now a measurement against the page images.

1. Draw at least 10 random body pages: `python3 scripts/pick_audit.py WS --pages 7-86,97-143 --n 12 --prefix V2-`. To compare two
   books or two versions, draw pages from each into the same audit folder (`--into`).
2. Have a reader who has not seen any version transcribe them from the images (`references/auditor-brief.md`; one helper, with the
   user's agreement; about 15,000 tokens a page). The people or helpers who proofread must not do it.
3. Compare: `python3 scripts/grade.py book.md WS/audit/key --prefix V2-`. Look at every difference on the page. Drop from the count
   the typist's slips you corrected on purpose and any mistake in the key.
4. Look at two audit pages yourself, image beside key. A key made by the same kind of reader as the text can share its blind spots;
   `check_pages.py` (both machine readings against the text) is the independent check on that.

| Grade | wrong, missing or added words per 1,000 |
|---|---|
| A | 0.5 or fewer |
| A- | up to 1 |
| B+ | up to 2 |
| B | up to 4 |
| C | up to 10 |
| D | more than 10 |

Say how big the sample was. No error in 5,000 words means the true rate is probably below 0.6 in 1,000, not that it is zero.

Results so far (12 to 14 random pages each, 23 December 2026):

| Book | Made by | Word errors | Grade |
|---|---|---|---|
| IV.C.7.b, June 2026 | version 1 to 3 | 66 in 4,934 (13.4 per 1,000) | D |
| IV.C.7.a, June 2026 | version 1 to 3 | 121 in 4,699 (26 per 1,000), and one page of the 14 missing | D |
| IV.C.7.a, November 2026 | 3.1 with two-reader fusion | 4 in 4,886 (0.8 per 1,000); on the December pages 6 in 5,187 (1.2) | A- to B+ |
| IV.C.7.a, December 2026 | the same, read through twice against the scan | 0 in 5,187 | A |
| IV.C.7.b, December 2026 | the proofread route | 0 in 4,934 | A |

A sample only speaks for the kinds of page in it. None of the 12 pages of IV.C.7.a came from its chronology (a three-column table), which
turned out to hold about four slips in every 1,000 words. Draw from every kind of page, or grade the odd section separately.
