#!/usr/bin/env python3
"""Deterministic prose gate.

This is the first working brick of the health gate. It enforces the machine-checkable
writing principles from rubric/eighty-principles.yaml, the ones a rule can decide with
no model in the loop:

  8   no hand-waved steps        13  no em dashes, no semicolons, no filler
  14  no announced explanations  16  prefer short words over long ones
  21  no oversell                41  vary sentence length
  48  prefer active voice        49  no vague quantifiers
  50  transitions carry logic    68  no rhetorical filler questions

The point of the whole project is here in small: quality is enforced by the system, so
a weak model cannot ship the slop these rules describe. A FAIL blocks the render. A
WARN is surfaced for the editor pass and the human, and does not block.

Usage:
    python3 prose_checker.py FILE [FILE ...]
    python3 prose_checker.py --selftest
"""
from __future__ import annotations
import re
import sys
from dataclasses import dataclass


@dataclass
class Hit:
    principle: int
    severity: str  # "FAIL" or "WARN"
    line: int
    col: int
    match: str
    note: str


def _rx(*words: str) -> re.Pattern:
    """A case-insensitive regex matching any of the given phrases at word boundaries."""
    parts = [r"\b" + re.escape(w) + r"\b" for w in words]
    return re.compile("|".join(parts), re.IGNORECASE)


# (principle, severity, pattern, note). Order is report order.
RULES: list[tuple[int, str, re.Pattern, str]] = [
    (13, "FAIL", re.compile(r"—"),            "em dash"),
    (13, "FAIL", re.compile(r"(?<!-)--(?!-)"),     "double hyphen used as an em dash"),
    (13, "WARN", re.compile(r"–"),            "en dash (fine only in a numeric range)"),
    (13, "FAIL", re.compile(r";"),                 "semicolon"),
    (13, "FAIL", _rx("delve", "in today's world", "it's important to note",
                     "it is important to note", "when it comes to", "at the end of the day",
                     "needless to say", "tapestry", "testament to", "in the realm of",
                     "ever-evolving", "ever-changing", "plethora", "myriad", "utilize",
                     "in conclusion", "last but not least", "first and foremost"),
                     "filler phrase"),
    (14, "FAIL", _rx("let us now explore", "let us explore", "let's dive in", "let's dive into",
                     "let's take a look", "in this section we will", "in this report we will",
                     "we will discuss", "we will explore", "as we can see", "as you can see",
                     "without further ado", "let me explain"),
                     "announced explanation"),
    (8,  "FAIL", _rx("it can be shown", "left to the reader", "left as an exercise"),
                     "hand-waved step"),
    (8,  "WARN", _rx("clearly", "obviously", "trivially"), "assumes the reader agrees it is easy"),
    (50, "FAIL", re.compile(r"(?im)^\s*(moreover|furthermore|additionally)\b|"
                            r"\b(moreover|furthermore)\b|\bin addition,"),
                     "empty connector, make the transition carry the reason"),
    (49, "WARN", _rx("several", "fairly", "somewhat", "various", "a number of", "a lot of",
                     "lots of", "numerous", "quite a few"),
                     "vague quantifier, give the real amount"),
    (21, "WARN", _rx("revolutionary", "groundbreaking", "breakthrough", "game-changer",
                     "world-class", "cutting-edge", "state-of-the-art", "seamless",
                     "paradigm shift"),
                     "oversell, state the claim at evidence strength"),
    (16, "WARN", _rx("demonstrate", "facilitate", "leverage", "endeavor", "commence",
                     "subsequently", "aforementioned", "prior to", "in order to"),
                     "long word where a short one would do"),
    (48, "WARN", re.compile(r"\b(is|are|was|were|be|been|being)\s+\w+ed\b", re.IGNORECASE),
                     "possible passive voice, prefer active and direct"),
]


def check_text(text: str) -> list[Hit]:
    hits: list[Hit] = []
    lines = text.splitlines()
    for i, line in enumerate(lines, start=1):
        for principle, severity, pat, note in RULES:
            for m in pat.finditer(line):
                if not m.group(0):
                    continue
                hits.append(Hit(principle, severity, i, m.start() + 1, m.group(0).strip(), note))
    hits.extend(_sentence_length(text))
    hits.extend(_rhetorical_questions(text, lines))
    return hits


def _sentence_length(text: str) -> list[Hit]:
    # Principle 41. If there are enough sentences and not one is short, the pace never
    # gives the reader room to breathe.
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    if len(sentences) < 6:
        return []
    lengths = [len(s.split()) for s in sentences]
    if min(lengths) > 8:
        return [Hit(41, "WARN", 0, 0, f"{len(sentences)} sentences, shortest is {min(lengths)} words",
                    "no short sentence for relief, vary the length")]
    return []


def _rhetorical_questions(text: str, lines: list[str]) -> list[Hit]:
    # Principle 68. A question is fine only when its answer is the next thing given. We
    # cannot judge that here, so we surface every question as a WARN for review.
    out: list[Hit] = []
    for i, line in enumerate(lines, start=1):
        if line.rstrip().endswith("?"):
            out.append(Hit(68, "WARN", i, len(line), line.strip()[-40:],
                           "question, keep it only if its answer is the next thing"))
    return out


def report(path: str, hits: list[Hit]) -> int:
    fails = [h for h in hits if h.severity == "FAIL"]
    warns = [h for h in hits if h.severity == "WARN"]
    if not hits:
        print(f"PASS  {path}  (no violations)")
        return 0
    print(f"{'FAIL' if fails else 'pass'}  {path}  ({len(fails)} fail, {len(warns)} warn)")
    for h in sorted(hits, key=lambda h: (h.severity != "FAIL", h.line, h.col)):
        loc = f"{h.line}:{h.col}" if h.line else "-"
        print(f"  [{h.severity}] p{h.principle:<2} {loc:>7}  {h.match!r}  {h.note}")
    return 1 if fails else 0


CLEAN = (
    "Git stores a snapshot, not a diff. Picture a row of photographs of your whole "
    "project, one per save. A commit is one photograph plus a note about the one before "
    "it. Follow the notes backward and you have the history. That is the entire model, "
    "and the rest of git is a convention on top of it."
)
SLOP = (
    "It's important to note that git is a revolutionary, cutting-edge tool; moreover, "
    "in this section we will delve into several groundbreaking concepts. It can be shown "
    "that commits are seamless."
)


def selftest() -> int:
    clean_hits = check_text(CLEAN)
    slop_hits = check_text(SLOP)
    clean_fails = [h for h in clean_hits if h.severity == "FAIL"]
    slop_fails = [h for h in slop_hits if h.severity == "FAIL"]
    ok = True
    if clean_fails:
        ok = False
        print("SELFTEST FAIL: clean sample produced hard fails:")
        report("clean", clean_hits)
    else:
        print(f"clean sample: PASS ({len(clean_hits)} warn)")
    if not slop_fails:
        ok = False
        print("SELFTEST FAIL: slop sample did not produce any hard fail")
    else:
        print(f"slop sample: correctly caught {len(slop_fails)} hard fails")
        report("slop", slop_hits)
    print("SELFTEST", "OK" if ok else "BROKEN")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--selftest":
        return selftest()
    worst = 0
    for path in argv:
        with open(path, encoding="utf-8") as f:
            worst = max(worst, report(path, check_text(f.read())))
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
