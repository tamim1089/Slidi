#!/usr/bin/env python3
"""Audit the Slidev source against the cognitive-slides rule set.

The skill ships scripts/audit_deck.py for .pptx. This is the same checks against
markdown + Vue: banned filler, topic-phrase headlines, headline length, slides
with no figure, checkpoint cadence, accent budget, and the tells the rules call
out by name. Errors must be fixed; warnings are places to look.
"""
import re, sys, glob, os

BANNED_TITLES = [
    r'^introduction to\b', r'^overview of\b', r'^advanced \w', r'\bbackground$',
    r'^summary of findings', r'^next steps$', r'^conclusion$', r'^case study$',
    r'^discussion$', r'^theory and practice$', r'^agenda$', r'^outline$',
]
BANNED_META = [
    "as you can see", "this slide shows", "i will now talk about",
    "please pay attention to", "this is important for the exam", "moving on to",
    "let me explain what this means", "here is a definition of",
    "this chart represents", "we will dive deeper",
]
BANNED_FLUFF = [
    "it is essential to understand", "in today's fast-paced", "crucial factors to keep in mind",
    "a deeper look reveals", "let's explore how this impacts", "furthermore, it is worth noting",
    "plays a pivotal role", "an array of complex elements", "to better appreciate this concept",
    "harness the power of", "in conclusion", "in summary", "to summarise", "to summarize",
]
AI_VOCAB = [
    "delve", "underscore", "showcase", "pivotal", "crucial", "robust", "tapestry",
    "testament", "vibrant", "meticulous", "intricate", "seamless", "holistic",
    "leverage", "fostering", "garner", "realm", "landscape of", "boasts",
]
WEAK = ["generally", "typically", "arguably", "somewhat", "fairly", "quite possibly", "more or less"]

def slides_of(path):
    """Split a module into slides.

    Slidev separates slides with a top-level ---. A --- immediately followed by
    key: value lines and another --- is per-slide frontmatter, not a separator,
    which is what the first version of this got wrong.
    """
    raw = open(path, encoding='utf-8').read()
    lines = raw.split('\n')
    # mask out fenced code so a --- inside a block never splits
    fenced, incode = set(), False
    for i, l in enumerate(lines):
        if l.startswith('```'):
            incode = not incode
        if incode:
            fenced.add(i)
    seps = [i for i, l in enumerate(lines) if l.strip() == '---' and i not in fenced]
    # a frontmatter pair: two separators with only key: value between them
    fm = set()
    for a, b in zip(seps, seps[1:]):
        inner = [l for l in lines[a+1:b] if l.strip()]
        if inner and all(re.match(r'^[\w-]+\s*:', l) or l.startswith(' ') for l in inner):
            fm.add(a); fm.add(b)
    cuts = [i for i in seps if i not in fm]
    chunks, prev = [], 0
    for c in cuts:
        chunks.append('\n'.join(lines[prev:c])); prev = c + 1
    chunks.append('\n'.join(lines[prev:]))
    return [c for c in chunks if c.strip()]

errors, warns, stats = [], [], {}

files = sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'modules', '*.md')))
n = 0
checkpoints, dividers, recovery, figured, noted = 0, 0, 0, 0, 0
headline_words = []

for f in files:
    mod = os.path.basename(f)
    for s in slides_of(f):
        n += 1
        loc = f"{mod} slide#{n}"
        layout = re.search(r'^layout:\s*(\S+)', s, re.M)
        layout = layout.group(1) if layout else 'default'
        body = re.sub(r'<!--.*?-->', '', s, flags=re.S)
        prose = re.sub(r'<[^>]+>', ' ', body)
        low = prose.lower()

        if layout == 'checkpoint': checkpoints += 1
        if 'ASK THE ROOM' in s: checkpoints += 1
        if layout == 'divider':    dividers += 1
        if layout == 'recovery':   recovery += 1

        h = re.search(r'^#\s+(.+)$', body, re.M)
        if h:
            title = h.group(1).strip()
            w = len(title.split())
            headline_words.append(w)
            for pat in BANNED_TITLES:
                if re.search(pat, title.strip().lower()):
                    errors.append(f"{loc}: banned topic-phrase headline: {title!r}")
            if w > 12:
                warns.append(f"{loc}: headline is {w} words: {title!r}")
        elif layout != 'recovery':
            errors.append(f"{loc}: no headline (only a recovery slide may omit one)")

        for p in BANNED_META:
            if p in low: errors.append(f"{loc}: meta-commentary {p!r}")
        for p in BANNED_FLUFF:
            if p in low: errors.append(f"{loc}: generated-prose tell {p!r}")
        for wd in AI_VOCAB:
            if re.search(r'\b'+re.escape(wd), low): warns.append(f"{loc}: AI-vocabulary {wd!r}")
        for wd in WEAK:
            if re.search(r'\b'+re.escape(wd)+r'\b', low): warns.append(f"{loc}: weak word {wd!r}")

        # a fenced code block is evidence too: CODE-01..10 treat a live
        # snippet as the dominant object, and REAL-08 requires it to run
        # evidence is a figure, an equation, a code block, or a data table
        has_fig = bool(re.search(r'<Fx\b|<img\b|\$\$|```|^\|.*\|.*\|', body, re.M))
        if has_fig: figured += 1
        elif layout not in ('divider', 'recovery', 'checkpoint'):
            errors.append(f"{loc}: no figure and no maths, so nothing proves the headline")

        if '<!--' in s: noted += 1

        # one accent path per slide: count accent-toned elements
        acc = len(re.findall(r"tone=[\"']accent[\"']|state:'accent'|k-accent|class=\"a\b", body))
        if acc > 9: warns.append(f"{loc}: {acc} accent-marked elements, budget is one critical path")

        # em dashes, per the deck's own writing constraint
        if '—' in prose: warns.append(f"{loc}: em dash in visible text")

stats.update(slides=n, checkpoints=checkpoints, dividers=dividers, recovery=recovery,
             figured=figured, notes=noted,
             mean_headline=round(sum(headline_words)/max(1,len(headline_words)), 1),
             max_headline=max(headline_words) if headline_words else 0)

print("=" * 62)
print("cognitive-slides audit")
print("=" * 62)
for k, v in stats.items():
    print(f"  {k:16} {v}")
content = n - dividers - recovery - checkpoints
ratio = content / max(1, checkpoints)
print(f"  {'content/checkpt':16} {ratio:.1f}   (target 5-7)")
if ratio > 8:  warns.append(f"deck: {ratio:.1f} content slides per checkpoint, target is 5 to 7")
if figured < n - dividers - recovery - checkpoints:
    warns.append("deck: some content slides carry no figure")

print(f"\nERRORS ({len(errors)})")
for e in errors: print("  ✗", e)
print(f"\nWARNINGS ({len(warns)})")
for w in warns[:40]: print("  ·", w)
if len(warns) > 40: print(f"  … {len(warns)-40} more")
sys.exit(1 if errors else 0)
