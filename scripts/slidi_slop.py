#!/usr/bin/env python3
"""slop.py: refuse to ship the machine register.

Substring matching on lowercased text, deliberately. A fuzzy check that tries to
be clever produces false positives, and a false positive that a person overrides
once gets overridden every time after that. Every hit here is either a real
problem or a two-second decision.
"""
import re, sys
from pathlib import Path

PUFF = [
    "stands as", "serves as", "is a testament", "a testament to", "plays a crucial",
    "plays a pivotal", "plays a key role", "plays a vital", "underscores the",
    "underscores its", "highlights the importance", "highlights its significance",
    "reflects broader", "reflects the broader", "contributing to the broader",
    "setting the stage", "marks a shift", "represents a shift", "key turning point",
    "evolving landscape", "focal point", "indelible mark", "deeply rooted",
    "in the heart of", "nestled", "boasts", "vibrant", "rich tapestry", "tapestry of",
    "groundbreaking", "cutting-edge", "state-of-the-art", "world-class", "best-in-class",
    "revolutionary", "transformative", "seamless", "seamlessly", "commitment to",
    "dedicated to providing", "diverse array", "wide range of", "comprehensive suite",
    "holistic", "unlock the", "unleash", "empower", "harness the", "elevate",
    "game-changer", "paradigm shift", "at the forefront", "pave the way",
]
VOCAB = [
    "delve", "deep dive", "dive into", "underscore", "showcase", "showcasing",
    "pivotal", "crucial", "robust", "meticulous", "intricate", "intricacies",
    "interplay", "garner", "bolster", "align with", "resonate", "foster a",
    "fostering", "enhance", "enhancing", "enduring", "valuable insights", "leverage",
    "navigate the", "realm of", "journey", "landscape of", "streamline", "myriad",
    "plethora", "notably,", "moreover,", "additionally,", "furthermore,",
    "in today's", "ever-evolving", "rapidly evolving",
]
WEASEL = [
    "experts argue", "experts say", "observers have", "industry reports",
    "several studies", "many researchers", "it is widely believed", "critics argue",
    "some argue", "some critics", "research shows", "studies have shown",
    "it is generally accepted", "widely regarded", "widely considered",
]
CHATTY = [
    "i hope this helps", "let me know", "feel free to", "would you like",
    "here's a", "here is a detailed", "great question", "certainly!", "of course!",
    "you're absolutely right", "as requested", "i've gone ahead", "in summary",
    "in conclusion", "overall,", "to sum up", "key takeaways", "it is important to note",
    "it's important to note", "it is worth noting", "worth noting that",
    "as an ai", "as a large language model",
]
HEDGE_FAKE = [
    "as of my last", "based on available information", "while specific details",
    "details are limited", "not widely documented", "not publicly available",
    "the sources provided do not", "maintains a low profile", "it is likely that",
]
PLACEHOLDER = [
    "[your name]", "insert ", "paste_", "lorem ipsum", "tbd", "todo:",
    "add if available", "figure x", "xx-xx",
]
RESIDUE = [
    ":contentreference", "oaicite", "oai_citation", "turn0search", "turn0image",
    "turn0news", "turn0file", "attributableindex", "[cite:", "(start_span)",
    "(end_span)", "grok-card", "grok_render_citation", "[attached_file:", "[web:1]",
    "ppl-ai-file-upload", ":::writing{", "utm_source=chatgpt", "utm_source=openai",
    "utm_source=copilot", "referrer=grok.com", "↩",
]
# Verbs only. Wordy constructions like "in order to" and "the fact that" are
# deliberately absent: 37.28 lists them as markers of *human* writing, and a
# checker that hunts them contradicts the guidance it is supposed to enforce.
STIFF = {
    "authored": "wrote", "utilise": "use", "utilize": "use", "utilization": "use",
    "relocated": "moved", "commenced": "started", "passed away": "died",
    "endeavoured": "tried", "ascertain": "find out", "facilitate": "help",
}
GROUPS = [("puffery", PUFF), ("ai-vocabulary", VOCAB), ("weasel", WEASEL),
          ("chat residue", CHATTY), ("fake hedge", HEDGE_FAKE),
          ("placeholder", PLACEHOLDER), ("tool residue", RESIDUE)]

# Escapes, never literals. A previous version stored the em dash as a literal
# character; a project-wide sweep that removed em dashes then rewrote this file
# too, turning the em-dash test into a hyphen test and producing 878 hits on a
# clean tree. A checker that stores its own patterns as literals will be
# corrupted by the very cleanup it exists to drive.
EMDASH = "\u2014"
CURLY_CHARS = "\u2018\u2019\u201c\u201d\u2026"

PARTICIPLE = re.compile(r",\s+(highlight|underscor|emphasi[sz]|ensur|reflect|symboli"
                        r"[sz]|contribut|cultivat|foster|encompass|enhanc|demonstrat|"
                        r"illustrat|showcas|allow|enabl|resonat|align)\w*ing\b", re.I)
NEGPAR = re.compile(r"\bnot (only|just|merely|simply)\b|\bit'?s not [^.]{0,40}, it'?s\b"
                    r"|\brather than merely\b", re.I)
TITLECASE = re.compile(r"^#{1,6}\s+(?:[A-Z][a-z]+\s+){2,}[A-Z][a-z]+\s*$")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿️]")
CURLY = re.compile(f"[{CURLY_CHARS}]")


def allowed(start: Path) -> set:
    """Terms this project is allowed to use, from the nearest .slopignore.

    Necessary, not a convenience. Half the vocabulary above is also ordinary
    technical English somewhere: a *commitment* is a cryptographic object, an
    account has *elevated* privileges, a curve has a *pivotal* point of
    inflection. Without a per-project exemption the checker cries wolf, and a
    checker that is overridden once is overridden every time after that.
    One lowercase term per line; blank lines and # comments ignored.
    """
    for d in [start.resolve()] + list(start.resolve().parents):
        f = d / ".slopignore"
        if f.exists():
            return {l.strip().lower() for l in f.read_text().split("\n")
                    if l.strip() and not l.startswith("#")}
    return set()


def audit(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    out = []
    # Blank the allowed phrases out of the copy we scan, rather than comparing
    # term against term. "elevated" must cover "elevate", and it only does if
    # the phrase is removed from the haystack before the needles are looked for.
    low = text.lower()
    for a in sorted(allowed(path.parent), key=len, reverse=True):
        low = low.replace(a, " " * len(a))
    for label, words in GROUPS:
        for w in words:
            if w in low:
                out.append(f"{label}: {w!r}")
    for m in PARTICIPLE.finditer(text):
        out.append(f"participle tail: {m.group(0).strip()!r} (37.4)")
    for m in NEGPAR.finditer(text):
        out.append(f"negative parallelism: {m.group(0)!r} (37.11)")
    for i, line in enumerate(text.split("\n"), 1):
        if TITLECASE.match(line):
            out.append(f"line {i}: Title Case heading (37.13)")
        if EMDASH in line and not line.lstrip().startswith(("#", "|", "//")):
            out.append(f"line {i}: em dash (37.16)")
        if EMOJI.search(line):
            out.append(f"line {i}: emoji (37.17)")
        if CURLY.search(line):
            out.append(f"line {i}: curly quote or ellipsis (37.19)")
        if line.strip() in ("----", "***", "___"):
            out.append(f"line {i}: thematic break (37.20)")
    for stiff, plain in STIFF.items():
        if stiff in low:
            out.append(f"stiff verb: {stiff!r} -> {plain!r} (37.28)")
    if re.search(r"^\s*[-*]\s+\*\*[^*]+\*\*\s*:", text, re.M):
        out.append("bold-lead bullet list (37.15)")
    return out


def main(paths):
    total = 0
    me = Path(__file__).resolve()
    for p in paths:
        if Path(p).resolve() == me:
            print(f"skipping {p}: a checker cannot be run against its own "
                  f"rule lists")
            continue
        hits = audit(Path(p))
        total += len(hits)
        if hits:
            print(f"\n{p}")
            for h in hits:
                print(f"  {h}")
    print(f"\n{total} hits")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or ["slides.md"]))
