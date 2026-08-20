# Slidi framework: the operating guide

Read this before writing a single slide. It is written for whoever is generating
the deck, human or model, and it assumes nothing.

The framework exists because slide defects are not caused by carelessness. They
are caused by content and geometry being decided in different files, so nothing
ever checks that the content fits the space. Here it does, arithmetically, before
anything renders.

---

## 0 · The shape of the work

Six steps, in this order. Doing them out of order is the single most expensive
mistake available, because every later step invalidates the earlier ones.

```
1. IDEAS      what are the 3-8 ideas? not slides, ideas.
2. EVIDENCE   for each idea, what evidence exists? find it before writing.
3. ARC        how many slides per idea, and where does the reality slide land?
4. BLOCKS     turn the evidence into Block objects. measure the figures.
5. TEMPLATES  pick a template per slide. let `pick()` shortlist, you decide.
6. VALIDATE   `deck.validate()` until errors is empty. then render.
```

If you find yourself choosing a template before you have the evidence, stop. You
are decorating, and the template you pick will force the content rather than
serve it.

---

## 1 · Ideas, not slides

**An idea is a claim large enough to need several slides and small enough to
state in one sentence.** "Pairings are expensive and that decides the primitive"
is an idea. "Pairings" is a topic. "A pairing costs 2.638 ms" is a slide.

A deck has between three and eight ideas. Fewer and it is a single argument that
should have been a paper section; more and the audience cannot hold the
structure.

Each idea gets:

- **one header slide** (`SECTION_OPEN` or `SECTION_OPEN_FIGURE`)
- **three to fifteen slides after it**, all headerless
- **one reality slide** (`APPLICATION`) if the idea runs five slides or longer

### Why headerless

A header marks the start of an *idea*. If every canvas carries a headline, the
headline stops being information and becomes furniture, and the audience stops
reading it by slide six. The framework enforces this: a template with
`has_header=True` inside an idea is a validation warning.

A headerless slide may carry a **tag**, three or four words in the top margin,
small and grey, when the idea is long and the audience needs a reminder of
where they are. A tag is not a headline. It never restates the claim.

```python
Slide(BY_NAME["FIGURE_LEFT"], {...}, tag="pairing cost")   # good
Slide(BY_NAME["FIGURE_LEFT"], {...}, tag="A pairing costs 2.638 milliseconds")
                                                            # that is a headline
```

---

## 2 · The arc inside an idea

```
  header            land the idea, one claim, one sentence of why now
    │
    ├─ slide 1      LOW or MEDIUM density. a landing, never a wall.
    ├─ slide 2      build. introduce the mechanism.
    ├─ slide 3      build. the mechanism working.
    ├─ ...
    ├─ slide k      APPLICATION. 55-85% through. the reality touch.
    ├─ ...
    └─ slide n      the consequence, or the limit
```

### Never open an idea on its densest slide

This is rule three and it is the one most often broken. The slide immediately
after a header is where the audience is orienting: they have just been told a new
idea is starting and they are looking for a foothold. Give them a figure and two
sentences, not a three-region canvas with a seven-row table.

The validator computes the idea's median density and warns when the first slide
exceeds it.

### Where the reality slide goes

An `APPLICATION` slide answers: *what does someone actually do differently
because of this?* It carries a named situation, real numbers, and a consequence
for a deployer.

Place it **after the mechanism is understood and before the idea closes**, which
in practice is between 55% and 85% of the way through.

- At the start it means nothing, because the audience does not yet know the
  mechanism it applies.
- At the very end it reads as an afterthought bolted on, and the idea loses its
  proper closing.

```python
# an idea of 8 slides: the application belongs at slide 5 or 6
idea.slides = [land, build, build, build, APPLICATION, consequence, limit, close]
```

**What an APPLICATION is not.** It is not a use-case list. It is not "this could
be used in healthcare, finance and IoT". It is one situation, named, with
numbers:

> A ward gateway serving forty infusion pumps polls each one every thirty
> seconds. At 8.27 ms per verification that is 11 seconds of CPU per hour, which
> fits on the controller already in the ward. At 400 ms it would not.

### Relief

A low-density slide at least every seven. `QUOTE_SOURCE`, `ASIDE_LIGHT`,
`SECTION_OPEN` and `STAT_HERO` all count. Never two in a row: two consecutive
light slides read as the talk losing its thread.

---

## 3 · Blocks

A Block is a piece of content that knows how tall it renders. Construct blocks
first; choose the template second.

| Block | Use for | Watch for |
|---|---|---|
| `Prose` | one or two short paragraphs | more than two paragraphs belongs in the notes |
| `Figure` | a published figure | **always** build with `Figure.measure()` |
| `Table` | measured numbers, comparisons | cells that wrap; keep them short |
| `Equation` | a claim in notation | single backslashes; three lines maximum |
| `Callouts` | naming the terms of an equation | beats a paragraph explaining it |
| `Code` | a runnable snippet | ten lines maximum, real output in comments |
| `Stat` | one number that is the argument | put the caveat in a table, not a footnote |
| `Quote` | someone else's checkable statement | **requires** a source URL |
| `Aside` | the light beat | **requires** a credit; one or two per deck |
| `Refs` | the source strip | pinned by the layout, costs no flow height |

### Search until you stop finding new things

Hundreds of queries, thousands of candidates, sixty kept. You are not looking
for enough figures, you are looking for the best figure for each claim, and you
cannot know which is best until you have seen fifty. The ones you discard are
what make the ones you keep defensible.

### Never take them all from one place

No more than about a third of a deck's figures may come from a single work. A
deck built entirely out of one book is that book with your headlines on it, and
it inherits that book's framing, order and omissions along with its pictures.
Count your citations by source; if the largest group is over a third, you stopped
searching too early.

### Two slides per idea must come from you

The validator can prove a slide fits and cannot tell you whether anyone should
care. Every idea needs at least one slide that could not have come from the
reading: a failure you saw, an opinion you will defend, a number you measured, a
thing you tried that did not work. Without those a deck is correct, legible,
well cited and dead.

### Always measure figures

```python
from slidi.blocks import Figure
fig = Figure.measure("public/figs/schnorr.png")   # reads size AND lettering
print(fig.min_width())    # the narrowest width at which the text is readable
```

`Figure.measure` runs the glyph measurement from `figure_metrics.py` and stores
the lettering height. `min_width()` then becomes a hard layout constraint: a slot
narrower than that is a validation error, not a report you read afterwards.

**Never construct a Figure by hand with `glyph_px=0`** unless the figure genuinely
has no text in it. A zero tells the framework "no lettering to protect" and the
legibility rule silently stops applying.

---

## 4 · Choosing a template

### Better: do not choose, and do not break the slides either

`slidi.suggest` ranks templates for content you have already divided into
slides. `slidi.solve` does the harder thing: hand it the whole stream of blocks
for an idea and it decides where the slide boundaries go, which template each
slide gets, and how tightly each figure is cropped, all at once.

```python
from slidi.solve import Atom, explain
print(explain([Atom(lede), Atom(fig, keep_with_previous=True), Atom(table)]))
```

It is Knuth and Plass's line-breaking algorithm one level up: blocks are words,
slides are lines, a template's slot geometry is the line width, and `slidi.cost`
is the badness function. Dynamic programming rather than a greedy pass, because
a slide that reads well on its own can leave the next one with a table and
nothing to put beside it.

`Atom` carries the manuscript's intentions: `glue` is the extra cost of breaking
before this block, and `keep_with_previous` forbids the break outright.

Two things it does that a person doing this by hand reliably gets wrong. It
searches template, slot assignment and figure crop *together*, because they
trade against each other: a figure that fails in a wide short box passes in a
tall one, or passes uncropped once the slide carries less prose. And it prefers
the gentlest crop that clears the legibility floor rather than the one with the
lowest total cost, because a smaller figure raises the fill fraction of
everything beside it and a cost-minimising search will keep cropping for that
reason alone.

Run on a real idea it produced three slides at 99% fill needing no crop at all,
where the same content laid out by hand had been cropped by 6% and left at 55%.


**Do not choose one. Ask what fits.** Picking a layout and then pouring content
into it is the wrong order, and it is the order that produces the two failures
people actually complain about: a slide that overflows, and a slide that is half
empty. Write the blocks first, then:

```python
from slidi.suggest import explain, suggest
print(explain([lede, table, note]))
# content: prose 1p / 68 chars, table 4x3, prose 1p / 41 chars
#
# 2 templates hold this. Best first:
#   APPLICATION        fill 39%   scenario=prose, table=table, consequence=prose
#   TABLE_LEDE         fill 38%   lede=prose, table=table, note=prose
```

`suggest()` returns the same thing as data, with the slot assignment ready to
pass to `Slide`. Read the fill number: it is the fraction of the slide's boxed
area the content occupies, and about 0.72 is right. The example above is telling
you something true and useful, a four-row table and two short sentences do not
fill a slide built for eleven-row tables. Either say more, or put a figure
beside it.

An empty result is information, not a failure. It means the content does not fit
any of the 28, which means it is two slides.

If you want to shortlist by kind rather than by measured content, `pick()` still
exists:

```python
from slidi.templates import pick
pick(["figure", "prose", "table"], density="high")
# -> [FIGURE_PROSE_TABLE, FIGURE_TABLE_UNDER, FIGURE_TABLE_SIDE, ...]
```

### The decision table

| You have | Use | Not |
|---|---|---|
| one figure that IS the claim | `FIGURE_FULL` | `FIGURE_LEFT` with a restating paragraph |
| a wide figure whose text is small | `FIGURE_FULL_NOTE` | any side-by-side; it will fail legibility |
| a figure and a paragraph | `FIGURE_LEFT` / `FIGURE_RIGHT` | alternate them across the deck |
| a figure and derived numbers | `FIGURE_TABLE_UNDER` | putting the numbers in prose |
| two figures compared | `FIGURE_PAIR_H` | two consecutive `FIGURE_FULL` slides |
| before and after | `FIGURE_PAIR_V` | two slides; the comparison dies at the boundary |
| four panels of one idea | `FIGURE_QUAD` | four unrelated figures |
| numbers are the argument | `TABLE_FULL` | a bar chart of four values |
| one number is the argument | `STAT_HERO` | a chart with one bar |
| two positions weighed | `COMPARE_TWO` | a pros-and-cons bullet list |
| an equation is the claim | `EQUATION_HERO` + `Callouts` | a paragraph explaining it |
| a derivation | `EQUATION_DERIVATION` | more than three steps |
| code and its effect | `CODE_TRACE` | `CODE_FULL` with no trace |
| a real consequence | `APPLICATION` | a use-case list |
| a checkable statement | `QUOTE_SOURCE` | an unsourced quote, ever |

### When two templates both fit

Prefer the one whose **fill** is closest to about 0.72, `suggest()` already
sorts that way. If two are equally well filled, take the **lower density** one
when this is the first slide of an idea, and the higher one when the room has
already landed.

---

## 4a · What the renderer guarantees, and what it therefore forbids

Every block renders **inside a raw `<div>`**. That single fact explains most of
the rules below, and it is the one thing to remember if you remember nothing.

**Markdown does not run inside raw HTML.** A markdown table written inside a
`<div>` prints its own pipe characters. So does a `$...$` span, a `**bold**`, and
a `- ` list. Blocks therefore emit HTML and only HTML. If you extend a block,
emit tags, never markdown.

**No blank lines inside a block, and no four-space indents.** A blank line
closes a raw HTML block; markdown then resumes, and a four-space indent turns
the next line into a code block that prints its own tags on the slide. `Prose`
joins paragraphs with a single newline and the renderer indents by two spaces
for exactly this reason. If you write a new block, do the same.

**Maths works anywhere, through `$...$`.** Because the framework routes every
text string through `tex()`, which turns dollar spans into the `<Kt>` component,
you can write `$X = g_2^{x}$` in prose, in a callout label, in a table cell, in
a stat label. Write single backslashes: `$\lambda$`, not `$\\lambda$`. A
doubled backslash inside an attribute is stripped and the control sequence dies
silently.

**The margin is in the geometry, not in CSS padding.** An absolutely positioned
box resolves `left`/`top` against its ancestor's *padding* box, so padding on
the slide container would be skipped entirely. `Slot.px()` therefore returns
canvas-absolute pixels with the margin already added. Never add padding to
`.slidi`; change `Metrics.pad_x` instead and both the stylesheet and the fit
calculation move together.

**The slot decides the type size, not the author.** `Slot.size` is one of
`title`, `lede`, `body`, `note`. It sets the CSS class *and* the number the
height estimate uses, so the validator and the browser cannot disagree about how
tall a line is. Put prose in the title slot and it comes out at title size; you
cannot get this wrong by forgetting.

**The slot decides vertical alignment too.** Text starts at the top, so that
when an estimate is a line short the clipping happens at the bottom, where a
reader expects a cut. Figures and equations centre, because they are objects
rather than flows, and a short one pinned to the top of a generous box is
exactly what reads as dead space.

---

## 5 · The validator, and what each message means

```python
report = deck.validate()
print(deck.report())
```

### Errors, these must be zero before rendering

| Message | What happened | Fix |
|---|---|---|
| `slot 'x' is required and empty` | the template needs that slot | fill it, or pick a template that does not require it |
| `slot 'x' takes figure/prose, got table` | wrong block type | move the block, or change template |
| `needs 499px of height, slot has 255px (cut ~10 lines)` | content too tall | cut the stated number of lines, or pick a taller slot |
| `needs 662px of width, slot has 483px (figure lettering falls below the legibility floor)` | the figure will be unreadable | use `FIGURE_FULL*`, or crop the figure to the panel that matters |
| `table columns ['Withheld'] will wrap` | a cell is too long | shorten that cell; do not shrink the type |
| `code line too long for 483px` | a source line overflows | refactor the line; never scroll horizontally |
| `no slot named 'x' on FIGURE_LEFT` | you invented a slot | check the template's slot names |

### Warnings, decide, do not ignore

| Message | What it is telling you |
|---|---|
| `opens on a high-density slide` | rule three; move a lighter slide first |
| `N slides and no APPLICATION` | the idea owes the room one consequence |
| `the APPLICATION lands at 30%` | too early; the mechanism is not understood yet |
| `two relief slides in a row` | the thread goes slack |
| `FIGURE_LEFT four times in a row` | alternate with `FIGURE_RIGHT` |
| `eight consecutive dense slides` | the room needs to rest |
| `under three slides is a point, not an idea` | fold it into a neighbour |
| `over fifteen and the header is forgotten` | split the idea |
| `no presenter note` | the elaboration has nowhere to live |
| `too much empty space: fills 43%` | an error, not advice: the canvas reads as unfinished. Say more, or take a template whose boxes are smaller |
| `dead space: content fills 62%` | the boxes are bigger than the content; say more, or run `suggest()` again and take a tighter template |

**A warning you decide to accept should be recorded in the presenter note**, so
the next person to open the file knows it was a decision rather than an
oversight.

---

## 6 · Edge cases

**A figure that fails legibility in every template.** It needs more width than
the canvas has. Three real options, in order: crop it to the panel that carries
the claim (phase 2 of `slidi_extract` produces panels); replot from the
underlying numbers if you have them; drop it and use a table. Shrinking the
slide's body font to make the ratio pass is cheating and the audience still
cannot read the figure.

**A table with more than twelve live cells.** Past twelve, a table stops being
read and starts being gestured at. Split it across two slides, or move the full
version to a handout and put the four rows that carry the argument on the slide.

**An idea with only two slides.** It is a point inside another idea. Fold it in.
If it genuinely cannot be folded, it is under-evidenced: find more evidence or
cut it.

**An idea with twenty slides.** There are two ideas in it. Find the sentence
where the claim changes and split there.

**No figure exists for a claim.** Check that you actually searched: run the
extractor over every source and grep the caption slugs. If nothing exists, the
claim's evidence is a table, an equation or code. `PROSE_SINGLE` is legitimate
for a genuinely non-visual argument and illegitimate as a place to put a claim
you could not evidence.

**A quote with no URL.** Do not render it. `Quote.render()` raises, deliberately.
An unsourced statement attributed to a named person is a fabricated record, and
no deck needs one badly enough.

**An aside with no credit.** Same: `Aside.render()` raises.

**Content that fits but looks wrong.** The validator checks arithmetic, not
composition. Render at 100dpi and read every slide. The framework removes a class
of defect; it does not remove the obligation to look.

---

## 7 · Density, and the trap on both sides

A slide can fail in two directions and both are common.

**Under-dense.** One figure, one sentence, half a canvas of white. This reads as
a marketing deck and signals the author had little to say. Symptoms: capacity
below 0.6 with only one block placed; a `FIGURE_FULL` where `FIGURE_TABLE_UNDER`
had the evidence available.

**Over-dense.** Content exceeds a slot and is clipped, or the slide has three
regions where two would carry the argument. Symptoms: the validator's height
errors; more than two body paragraphs.

The band between them is wide. Aim for `capacity ≈ 0.9` with every required slot
filled, and let the validator keep you inside it.

**Density should vary across the deck.** A measured-result slide is dense; a
slide making one structural claim is not. A deck where every slide has the same
density reads as generated, because it is the signature of a template applied
uniformly rather than evidence placed deliberately.

---

## 8 · A worked build

```python
from pathlib import Path
from slidi.blocks import Prose, Figure, Table, Refs
from slidi.templates import BY_NAME
from slidi.deck import Slide, Idea, Deck
from slidi.render import render_deck

# 1. evidence first
curve = Figure.measure("public/figs/ec-add.png")
costs = Table(["Operation", "Cost"],
              [["pairing", "2.638 ms"], ["G1 scalar multiply", "297.9 us"],
               ["field multiply", "34.3 ns"]])

# 2. the header that opens the idea
opener = Slide(
    BY_NAME["SECTION_OPEN"],
    {"header": Prose(["A pairing is expensive, and that decides the primitive"]),
     "lede": Prose(["Everything after this is a consequence of one measurement."])},
    notes="Do not read the header. State the measurement and let them read.")

# 3. a landing slide: low density, one figure, two sentences
land = Slide(
    BY_NAME["FIGURE_FULL_NOTE"],
    {"figure": curve,
     "note": Prose(["The chord rule turns a set of points into a group.",
                    "Nothing else about the geometry is used again."])},
    refs=Refs(["Costello, Pairings for Beginners, Fig. 2.5"]),
    notes="Say: assumption, heavily attacked since 1985. Not a theorem.")

# 4. the dense slide, once they have landed
dense = Slide(
    BY_NAME["FIGURE_TABLE_UNDER"],
    {"figure": Figure.measure("public/figs/bls12381-ops.png"),
     "note": Prose(["One pairing is roughly 77,000 field multiplications."]),
     "table": costs},
    refs=Refs(["Doerner et al., IACR ePrint 2023/602, Table 1"]),
    notes="Stay silent while they read the table. Then one sentence.")

# 5. the reality slide, past the midpoint
app = Slide(
    BY_NAME["APPLICATION"],
    {"scenario": Prose(["A ward gateway serves forty infusion pumps and polls "
                        "each one every thirty seconds."]),
     "table": Table(["Quantity", "Value"],
                    [["verifications per hour", "4,800"],
                     ["at 8.27 ms each", "11 s of CPU per hour"],
                     ["at 400 ms each", "32 min per hour, impossible"]]),
     "consequence": Prose(["The cost model is what decides whether the gateway "
                           "already in the ward is sufficient."])},
    notes="This is the slide a deployer remembers.")

idea = Idea("Pairing cost", opener=opener, slides=[land, dense, app])
deck = Deck("Selective disclosure credentials", ideas=[idea])

print(deck.report())          # fix everything before rendering
render_deck(deck, Path("deck"))
```

---

## 9 · What the framework does not do

It does not choose your claims. It does not find your evidence. It does not know
whether a figure supports the sentence above it, and it never will, because that
is a question about meaning and everything here is arithmetic over geometry.

It does not know that a table is boring, that a figure is the wrong figure, or
that a claim is false.

What it does is remove one entire class of failure: content that does not fit
where it was put. That class caused four rebuilds of a real deck before this
existed. It will not cause a fifth.

### Still read the slides

The framework's arithmetic is only as good as its model of the browser, and that
model has been wrong before. Every one of these was found by rendering, not by
reasoning:

- padding on the slide container did nothing, because absolutely positioned
  children resolve against the padding box;
- tables printed their own pipe characters, because markdown does not run inside
  raw HTML;
- a figure was modelled as overflowing when `object-fit: contain` means it
  shrinks instead, so the legibility check was measuring the wrong width;
- a slide with no overflow anywhere still looked broken, because every box was
  under half full;
- the second paragraph of a two-paragraph block printed its own `<p>` tags,
  because a blank line closed the HTML block and a four-space indent made
  markdown read what followed as code.

Each is now encoded, as geometry, as a renderer rule, as `fitted_width()`, as
the fill warning. The next one is not. Export to PDF, rasterise at 130dpi, and
look at every slide. A contact sheet of thumbnails is not looking.
