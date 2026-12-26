#!/usr/bin/env python3
"""scriptcheck.py BOOK.json [--long N] -> places of a finished script that will sound wrong, found without the voice or the listener. Run it before recording.
  MARK    a full stop, comma or colon that stands in the text and not in the sound: the voice runs over it ("H US military men")
  COUNT   text and sound have not the same number of words: a sound sits on the wrong word, or a word has none (names of two words with one sound are normal: skim)
  STOP    a pause straight after a word that never ends a clause ("the,", "of."): a bracket, a quotation mark or dots of the print left it there
  HANG    a phrase that ends in the bare number or letter of the next item ("...; Two.")
  TWICE   the same word twice in a row
  SIGN    a figure or a sign that a voice cannot say was left over (a slash, a bracket, an "@")
  LETTER  the letter A said as the article ("Option uh is"), the article said as the letter, or the I of "Part I" said as the pronoun
  SMALL   a sentence that begins with a small letter; its beginning may have been cut off
  LONG    more than N sounds (235, about 16 seconds) without a mark to breathe at: put a comma for the ear into BREATHS of say_project.py ("last words|next words")
"""
import argparse, collections, json, re
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("book"); ap.add_argument("--long", type=int, default=235); a = ap.parse_args(); C = collections.Counter()
NEVER = "the a an of to in by with from for and or but that which would should could will may might must have has had is are was were be been than as at on into its their his our if whether not".split()
ALWAYS = set("the a an its their his our into than from with of to in by for on at".split()); OPENS = set("and or but if as however indeed in at of for by with on to under after before when where while though although not no perhaps even especially including particularly say for".split())
LETTERED = set("part phase point section article chapter annex title item option alternative category paragraph subparagraph plan package program enclosure appendix tab course case zone class group type table figure map exhibit attachment step reference corps schedule track".split())
FIGURE = set("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred".split())
NUM = "One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve|[A-H]"
def say(k, *x): C[k] += 1; print(f"{k:5}", *x)
for name, ev in json.load(open(a.book, encoding="utf-8")):
    S = []                                                   # sentences with all their pieces
    for k, v, x in ev:
        if k != "p": continue
        if x or not S: S.append([x, v])
        else: S[-1][1] += " " + v
    for i, (x, v) in enumerate(S):
        w, u = x.split(), v.split()
        if len(w) == len(u):
            for j, (p, q) in enumerate(zip(w, u)):
                if re.search(r"[.,;:?!…]", p[-2:]) and not re.search(r"[.,;:?!…]", q[-2:]) and not re.fullmatch(r"(?:Mr|Mrs|Ms|Dr|Jr|St)\.|(?:[A-Z]\.)+", p): say("MARK", name, "|", " ".join(w[max(0, j - 4):j + 4]), "|", p, q)
            for j in range(1, len(w)):
                p, q, l = re.sub(r"\W", "", w[j]), re.sub(r"[^\w]", "", u[j]), re.sub(r".*-|\W", "", w[j - 1]).lower().removesuffix("s"); say_it = " ".join(w[max(0, j - 5):j + 4])
                if p == "A" and not re.search(r"[.?!:;\"']$", w[j - 1]) and ("ˈ" in u[j]) != (l in LETTERED or not w[j][-1].isalpha() or w[j - 1].isupper()) and l not in FIGURE: say("LETTER", name, "|", say_it, "| A said as the", "letter" if "ˈ" in u[j] else "article")
                if p == "I" and l in LETTERED and w[j][-1].isalpha() and w[j - 1][-1].isalpha() and w[j + 1:] and w[j + 1][0].islower(): say("LETTER", name, "|", say_it, "| I said as the pronoun")
        elif abs(len(w) - len(u)) > 2: say("COUNT", name, "|", len(w), "words,", len(u), "sounds |", x[:120])
        for m in re.finditer(r"\b(" + "|".join(NEVER) + r")([,;:.]) (\w+)", x, re.I):
            w = m[1].lower()
            if m[1] == "A" or m[2] in ",:" and (m[3].lower() in OPENS or w not in ALWAYS) or w in ("that", "this", "not", "is", "was") and m[2] != ";": continue        # "independent of, and prior to, ..." is good English
            say("STOP", name, "|", x[max(0, m.start() - 50):m.end() + 40])
        if re.search(rf"[;:,] (?:and |or )?(?:{NUM})\.$", x): say("HANG", name, "|", x[-80:], "||", S[i + 1][0][:50] if i + 1 < len(S) else "")
        for m in re.finditer(r"(?<![-\w])([A-Za-z]{2,}) \1\b", x):
            if m[1].lower() not in "that had in van ha pour one two three four five six seven eight nine zero oh".split(): say("TWICE", name, "|", x[max(0, m.start() - 40):m.end() + 40])
        for m in re.finditer(r"\S*[\d/\[\]_@#=*&%$°<>{}|\\~^+⟨⟩]\S*", x): say("SIGN", name, "|", x[max(0, m.start() - 40):m.end() + 40])
        if x[:1].islower() and i and not re.fullmatch(rf"(?:{NUM}|[A-Z]|[A-Z][a-z]+(?:-[a-z]+)?)[.]", S[i - 1][0]): say("SMALL", name, "|", S[i - 1][0][-40:], "||", x[:60])
        for y in re.split(r"(?<=[.,;:?!…]) ", v):
            n = len(re.sub(r"[ˈˌ ]", "", y))
            if n > a.long: say("LONG", name, "|", n, "sounds |", x[:300])
print(", ".join(f"{v} {k}" for k, v in C.most_common()) or "nothing to look at")
