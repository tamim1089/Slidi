# Slidi

A layout framework, a figure pipeline and a prose checker for building technical
slide decks in [Slidev](https://sli.dev), written while making one and rewritten
every time the render disagreed with the plan.

The premise is that most of what goes wrong with a generated deck is measurable
before anyone looks at it. A figure whose lettering is smaller than the body text
is unreadable at the back of the room, and that is arithmetic. A block that needs
more vertical space than its box has will overflow, and that is arithmetic too.
So is a slide that is 39% full. Slidi computes those numbers first and refuses to
render until they come out.

---

## Building a deck

**Start with [`BUILDING-A-DECK.md`](BUILDING-A-DECK.md).** It is the order of
work, what to read before starting, which script runs at which step, and how to
verify an exported deck when you cannot see images.

---

## What is here

| Directory | Contents |
|---|---|
| `framework/` | The layout model: blocks, slots, 28 templates, deck-sequence rules, and a renderer that generates the stylesheet from the same geometry the validator measured |
| `scripts/` | Figure extraction, classification, legibility measurement, margin trimming, web harvesting with a provenance ledger, a prose checker, and a vision-free verifier for an exported PDF |
| `skills/` | The written guidance, 4,275 lines of it, including the complete failure catalogue |
| `decks/` | A finished 47-slide deck on BBS+ selective-disclosure credentials for consortium healthcare |
| `components/` | Vue components that survive Slidev's markdown pipeline |
| `ledger/` | Every file the harvester downloaded, with URL, size and SHA-256 |
| `notes/`, `assets/` | Working notes and the paper this began from |

---

## The layout framework

Slides are built from typed objects, not from markdown that happens to look right.

```python
from slidi.blocks import Prose, Figure, Table, Equation, Refs
from slidi.templates import BY_NAME
from slidi.deck import Slide, Idea, Deck

fig = Figure.measure("public/figs/ec-add.png", src="/figs/ec-add.png")

slide = Slide(BY_NAME["FIGURE_FULL"], {
    "figure": fig,
    "line": Prose(["The chord rule turns a set of points into a group."]),
}, refs=Refs(["Costello, Pairings for Beginners, Fig. 2.5"]),
   notes="Say: assumption, heavily attacked since 1985. Not a theorem.")
```

Eleven block types (`Prose`, `Figure`, `Table`, `Equation`, `Callouts`, `Code`,
`Stat`, `Quote`, `Aside`, `Refs`) each know their own height at a given width.
A `Slot` is a rectangle that declares which block kinds it accepts, what type
size it sets, and where its content sits vertically. A `Template` is a set of
slots whose geometry is checked for overlap at import time, so two boxes cannot
collide by construction.

### Do not choose a template. Ask what fits.

Picking a layout and then pouring content into it is how slides end up
overflowing or half empty. Write the blocks first:

```python
from slidi.suggest import explain
print(explain([lede, table, note]))
```

```
content: prose 1p / 68 chars, table 4x3, prose 1p / 41 chars

2 templates hold this. Best first:
  APPLICATION        fill 39%   scenario=prose, table=table, consequence=prose
  TABLE_LEDE         fill 38%   lede=prose, table=table, note=prose
```

The fill number is the fraction of the slide's boxed area the content occupies.
About 0.72 is right. The reply above is telling you something true: a four-row
table and two short sentences do not fill a slide built for eleven-row tables.
An empty result means the content does not fit any of the 28, which means it is
two slides.

### What the validator refuses

```
7 slides across 1 ideas
errors 0   warnings 3

  warn   slide 5 (TABLE_LEDE): dead space: content fills 43% of the boxed area
  warn   slide 6 (APPLICATION): dead space: content fills 39% of the boxed area
```

Errors block a render. Warnings are decisions you have to make.

| Error | Meaning |
|---|---|
| overflow | The block needs more height than its slot has, by this many pixels and roughly this many lines |
| lettering | The figure renders this wide and needs that wide for its own text to reach half the slide's body size |
| slot mismatch | This slot does not take that kind of block, and here are the names it does take |

| Warning | Meaning |
|---|---|
| dead space | Every box is under half full |
| opens on a high-density slide | The first slide after a header is a wall, not a landing |
| N slides and no APPLICATION | An idea this long owes the room one concrete consequence |
| two relief slides in a row | The thread goes slack |
| no presenter note | The elaboration has nowhere to live |

### Ideas, not slides

A header marks an idea, not a canvas. One section opener per idea, then the
idea runs headerless for three to fifteen slides. Never open an idea on its
densest slide. An idea longer than five slides earns a slide showing what the
mechanism costs somebody in practice, placed between 55% and 85% of the way
through, after the mechanism is understood and before the idea closes.

`framework/GUIDE.md` is the operating guide, and
`framework/tests/test_framework.py` checks 24 invariants, including that no two
slots overlap in any of the 28 templates and that the rectangle the validator
measured appears verbatim in the generated stylesheet.

---

## The figure pipeline

Figures come from published papers. Nothing in a deck built with this is drawn by
hand in the deck's own style, because a diagram invented to illustrate a concept
that already has a famous published figure is worse than the famous one and
carries no citation.

```bash
# search the open web, download, extract figures, delete the PDF, log the URL
python3 scripts/slidi_harvest.py "elliptic curve pairing tutorial" --out corpus/figs

# extract from a PDF you already have
python3 scripts/slidi_extract.py paper.pdf --out corpus/figs

# check every figure in a deck against the legibility floor
python3 scripts/slidi_legibility.py decks/zkp-consortium-healthcare
```

`slidi_extract.py` runs five phases: caption anchoring, vector-region detection
via PyMuPDF drawing operators, a content gate, perceptual-hash de-duplication at
Hamming distance 6, and legibility annotation. The vector phase returns the
individual panels of a multi-panel figure, which is what lets a slide crop to the
panel it needs instead of shrinking the whole plate until nothing is readable.

`figure_metrics.py` decides whether a candidate is a figure or a slab of body
text that happened to sit under the word "Figure". It uses connected components,
morphology and projection profiles, no model. On a labelled set it scores 19/20;
on 490 real extractions it accepts 380, sends 107 for review and rejects 3.

The legibility rule is the one that changes decks: **a figure's own lettering
must be at least half the slide's largest non-title font.** It is expressed as a
layout constraint, so `Figure.min_width()` returns the width the figure needs and
the validator compares it against the width the figure will actually occupy after
`object-fit: contain` has scaled it, which a short slot reduces.

---

## The prose checker

```bash
python3 scripts/slidi_slop.py decks/*/modules/*.md
```

Substring and regex checks for the register that machine-written text falls into:
puffery, the participle tail, weasel attribution, negative parallelism, Title Case
headings, em dashes, emoji, curly quotes, placeholder text, and the literal
markup residue that various chat tools leave behind. A `.slopignore` at the
repository root holds the terms of art this subject genuinely needs, because
*commitment* is a cryptographic object and *elevated* is what break-glass grants.

Run on this project's own deck it found two negative parallelisms, a stray
ellipsis and three false alarms. All five have been dealt with.

The rules it enforces are written out at length in
`skills/slidev-ultimate.md`, Part 37.

---

## The deck

`decks/zkp-consortium-healthcare/` is 47 slides on BBS+ signatures, selective
disclosure, threshold issuance and break-glass access for a consortium of
hospitals that share no central authority. It is the deck the framework was
extracted from.

```bash
cd decks/zkp-consortium-healthcare
npm install
npx slidev                                   # http://localhost:3030
npx slidev export --format pdf --output deck.pdf
```

---

## What is not in this repository

The papers and books the figures came from. They belong to their authors, and a
public mirror is not ours to provide. `sources/papers/MANIFEST.md` lists which
works were used and how to get them, and `ledger/downloads.jsonl` records URL,
byte count and SHA-256 for everything the harvester fetched.

The extracted figure corpus is also excluded. It is rebuilt from the sources by
`scripts/slidi_extract.py`. The 66 figures the deck actually uses are committed,
each cited on the slide it appears on.

---

## Requirements

Python 3.10 or newer, with `PyMuPDF`, `opencv-python`, `Pillow` and `numpy` for
the figure pipeline. The framework itself needs only the standard library. Node
18 or newer for Slidev. `pdftoppm` from poppler-utils if you want to rasterise an
export and look at every slide, which you should.

```bash
pip install pymupdf opencv-python pillow numpy
```

---

## One rule

Render it and look at every slide.

Four of the bugs in this repository's history were invisible in the source and
obvious in the render: CSS padding that did nothing because absolutely positioned
boxes resolve against the padding box, a table that printed its own pipe
characters because markdown does not run inside raw HTML, a figure modelled as
overflowing when `object-fit: contain` means it shrinks instead, and a paragraph
that printed its own `<p>` tags because a blank line closed the HTML block.

Each of those is now encoded as a rule or a test. The next one is not. Export to
PDF, rasterise at 130 dpi, and read the slides. A contact sheet of thumbnails is
not reading them.
