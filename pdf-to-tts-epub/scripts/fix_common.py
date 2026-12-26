"""fix_common.py -- GENERIC, document-agnostic OCR repairs applied to every document.

  WORD   : exact non-word -> correct word. Keys are all non-dictionary tokens, applied
           \\b-anchored, so a real word can never be altered. These are universal OCR
           misspellings (missing/extra letters, run-togethers) seen across many scans --
           NOT proper nouns or domain terms (those belong in a per-document fix module).
  REGEX  : rejoin a word the scanner split across a line break ("organi- zation").

Most single-character OCR confusions (a<->e, m<->n, c<->e, the 'w'->vl/vr family, etc.)
are handled automatically and generically by fuzzfix.py against the dictionary, so they
are deliberately NOT listed here. Keep this file generic; put document-specific fixes in
a per-document fix_<id>.py."""

import re

WORD = {
    # universal misspellings (missing/extra/transposed letters; not single-sub fixable)
    "goverment": "government", "govemment": "government", "enviroment": "environment",
    "managment": "management", "developement": "development", "occured": "occurred",
    "seperate": "separate", "definately": "definitely", "recieve": "receive",
    "neccessary": "necessary", "accomodate": "accommodate", "begining": "beginning",
    "commited": "committed", "comittee": "committee", "independant": "independent",
    "existance": "existence", "maintainance": "maintenance", "occassion": "occasion",
    "refered": "referred", "concious": "conscious", "publically": "publicly",
    "disasterous": "disastrous", "adress": "address", "arguement": "argument",
    "judgement": "judgment", "acknowledgement": "acknowledgment",
    "tbe": "the", "tbat": "that", "witb": "with", "amd": "and", "te": "the",
    "ofthe": "of the", "andthe": "and the", "tothe": "to the", "inthe": "in the",
    "atthe": "at the", "onthe": "on the", "forthe": "for the", "froma": "from a",
    # universal run-togethers (missing hyphen/space)
    "selfdetermination": "self-determination", "selfgovernment": "self-government",
    "selfdefense": "self-defense", "selfhelp": "self-help", "selfinterest": "self-interest",
    "longterm": "long-term", "shortterm": "short-term", "lowlevel": "low-level",
    "highlevel": "high-level", "wellbeing": "well-being", "wellknown": "well-known",
    "buildingup": "building up", "yearold": "year-old", "fulltime": "full-time",
    "parttime": "part-time", "decisionmaking": "decision-making",
}

REGEX = [
    # rejoin words split across a line break (separators: hyphen, underscore, dot, newline,
    # stray quote/space). These cover the common page-wrap and column-break splits.
    (r"organi[-_.\s'’]+zation", "organization"),
    (r"organi[-_.\s'’]+zations", "organizations"),
    (r"recon[-_.\s'’]+struction", "reconstruction"),
    (r"admini[-_.\s'’]+stration", "administration"),
    (r"govern[-_.\s'’]+ment", "government"),
    (r"con[-_.\s'’]+stitution", "constitution"),
    (r"inter[-_.\s'’]+national", "international"),
    (r"sta[-_.\s'’]+bility", "stability"),
    (r"possi[-_.\s'’]+bility", "possibility"),
    (r"respon[-_.\s'’]+sibility", "responsibility"),
    (r"dis[-_.\s'’]+cussion", "discussion"),
]
