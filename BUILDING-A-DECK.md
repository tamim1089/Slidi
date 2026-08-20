# Building a deck with Slidi

Read this first, in full, before touching anything. It is the order of work and
the list of what to read. It assumes you cannot see images, which changes one
step badly and is dealt with in step 8.

If you follow this and the deck is still bad, the fault is in the writing, not
the layout. Layout is solved here. Writing is not, and steps 3 and 4 are the
ones that decide whether anyone wants to sit through the result.

---

## Read these, in this order, before you start

| Order | File | What it is for | Read how much |
|---|---|---|---|
| 1 | `framework/GUIDE.md` | the six steps, the block and template reference, what every validator message means | all of it, 470 lines |
| 2 | `skills/slidev-ultimate.md` Part 37 | the register you must not write in, and the enforcement script | all of Part 37 |
| 3 | `skills/slidev-ultimate.md` Part 36b | source diversity, and why a correct deck can still be dead | both sections |
| 4 | `skills/slidev-ultimate.md` Parts 2.3, 2.3a, 6.1, 6.1a, 6.1b | the four rendering traps that have each cost a rebuild | those five sections |
| 5 | `python3 -m slidi templates` | the catalogue of 28 layouts with slot names | skim, then keep it open |
| 6 | an existing `decks/*/build.py` | what a finished build script looks like | one idea's worth |

Do not read the whole skill file end to end. It is 4,300 lines and most of it is
reference you will look up when the validator names a section.

---

## The scripts, and when each one runs

| Script | When | What it answers |
|---|---|---|
| `scripts/slidi_harvest.py` | step 2 | search the open web, download, extract figures, delete the source, log the URL |
| `scripts/slidi_extract.py` | step 2 | pull figures out of a PDF you already have |
| `scripts/figure_metrics.py` | step 2, via the framework | is this a figure or a slab of body text, and how tall is its lettering |
| `scripts/slidi_trim.py` | step 2 | crop dead margin so a figure's lettering clears the floor |
| `scripts/slidi_legibility.py` | step 2 | which figures are too small to read, before you plan around them |
| `slidi.solve` | step 5 | decides slide breaks, templates and figure crops together, by dynamic programming over the block stream |
| `python3 build.py` | steps 5 to 7 | the validator: fit, legibility, emptiness, and the sequence rules |
| `scripts/slidi_slop.py` | step 7 | is any of this written in the machine register |
| `scripts/slidi_verify.py` | step 8 | everything a person would catch by paging through the PDF |

---

## The eight steps

Doing them out of order is the most expensive mistake available, because each
one invalidates the ones before it. In particular: **do not choose a template
before you have the figure, and do not write a slide before you have written the
manuscript.**

### 1 · Ideas, not slides

Decide the three to eight *ideas*. Not topics, not sections, not slides. An idea
is a claim you could defend for ten minutes. Write them down before anything
else and name the one sentence the whole deck hangs on.

Each idea gets 3 to 15 slides, one header slide at the front, and headerless
after that. Fewer than three slides and it was a point belonging inside its
neighbour. More than fifteen and the room has forgotten the header.

### 2 · Gather thousands of resources, before a word of prose

Not a source. Not five. **Search until you stop finding new things**, which for
any real subject is hundreds of queries and thousands of candidate items. This
is the step people cut, and cutting it is what produces a deck that is a reskin
of whichever book came up first.

Everything after this is shaped by what you found, which is why finding it later
means rewriting.

**What the volume is for.** You are not looking for enough figures. You are
looking for the *best* figure for each claim, and you cannot know which is best
until you have seen fifty. A thousand candidates yielding sixty used is a normal
ratio. The ones you throw away are what make the ones you keep defensible.

**Search along every axis, not one.** Rerun the same idea in the vocabulary of
each field that touches it, in each decade it was active, and in each register:

```bash
# breadth: the same concept, many phrasings, many venues
for q in "elliptic curve pairing tutorial" "bilinear map cryptography lecture notes" \
         "pairing based signatures survey" "Weil Tate pairing implementation" \
         "pairing friendly curves benchmark" ; do
  python3 scripts/slidi_harvest.py "$q" -n 25 --out corpus/figs
done
```

Then go where a search engine does not: the specification, the standards body,
the reference implementation's own documentation, the original paper the book's
figure was redrawn from, conference talk slides, lecture notes, a maintainer's
write-up of an outage. Every one of those fails differently, which is the point.

**Keep the ledger honest.** Every fetch lands in `ledger/downloads.jsonl` with
its URL, size and SHA-256. That file is the record of what the deck was built
from once the sources are deleted.

**Then measure everything before you plan around it.**

```bash
python3 scripts/slidi_harvest.py "elliptic curve pairing tutorial" --out corpus/figs
python3 scripts/slidi_extract.py somepaper.pdf --out corpus/figs
python3 scripts/slidi_trim.py 'decks/<name>/public/figs/*.png'
```

Three hard rules here.

**Never draw a figure.** If a concept has a canonical published figure, use that
one and cite it. A diagram you invent is worse than the famous one and carries no
citation.

**Never take them all from one place.** No more than about a third of the figures
from any single work. Fifty-five figures out of one book is that book with your
headlines on it, and it inherits the book's framing and omissions along with its
pictures. Keep searching after the first good source: the original paper, the
specification, a measurement study, a talk, a production write-up. Each fails
differently, which is the point.

**Measure every figure before you plan around it.** A figure whose own lettering
is below half the slide's body size is unreadable from the back of the room, and
the framework will refuse it. Find that out now, not in step 6.

```python
from slidi.blocks import Figure, M
f = Figure.measure("public/figs/x.png", src="/figs/x.png")
print(f.min_width(M), f.fitted_width(896, 423))   # needs, gets
```

If `min_width` exceeds what the biggest slot can give, crop the figure to the
region that carries the claim. If cropping would remove a labelled node, drop the
figure instead. A truncated diagram is worse than no diagram.

### 3 · The arc, and where reality lands

For each idea decide the slide count, and place one slide showing what the
mechanism costs somebody in practice, between 55% and 85% of the way through.
Earlier and it means nothing because the mechanism is not understood. Later and
it reads as an afterthought. The validator enforces both ends.

Never open an idea on its densest slide. The first slide after a header is a
landing.

### 4 · The design document. One file, two paragraphs per slide, before any code.

**Write `plan/MANUSCRIPT.md` before you write a single line of `build.py`.**
This file is not optional, not a summary, and not written afterwards. If it does
not exist, you are not ready to build and nothing you produce will be worth
looking at.

Every slide in the deck gets a numbered entry with **exactly two paragraphs**.

**Paragraph one is the design.** Written for whoever has to rebuild this slide
and must not guess. It states, in prose rather than a list:

- the template chosen and why that one rather than the two nearest
  alternatives, in terms of the evidence rather than in terms of taste;
- what occupies each slot, named slot by slot;
- which figure, its source and figure number, its pixel dimensions, its
  measured lettering height, the width it needs to clear the legibility floor
  and the width the slot actually gives it;
- whether it was cropped, to what, and what was removed;
- the scaling: whether the figure is width-bound or height-bound in that
  slot, and what that means if the figure is ever replaced;
- the information on the canvas: how many lines of prose, how many table
  rows, how many code lines, and the fill fraction you expect;
- what was deliberately left off the canvas and pushed into the spoken note.

**Paragraph two is the teaching.** What the presenter actually says while the
slide is up, in the presenter's voice, not a description of what they might say.
It must carry:

- the claim, stated once, in words the room already has;
- where this connects backwards to an earlier slide and forwards to a later one,
  named by number, so the deck is an argument rather than a sequence;
- the thing that is not on the canvas and never will be: the history, the
  motivation, the objection somebody in the room is about to raise;
- something of yours. A failure you saw with the date and what it cost, an
  opinion you will defend and the reason, a number you measured, a thing you
  tried that did not work. At minimum one slide per idea must carry this, and
  more is better.

**Craft every slide.** Not "fill in the template" and not "write until the
validator stops complaining". Ninety slides is ninety separate acts of design,
and the difference between a deck people remember and a deck people endure is
almost entirely made here, before any code exists.

Why this is a hard rule: prose written inside a build script, between two
validator error messages, is prose optimised to clear an error message. It comes
out correct, cited, legible and dead. There is a deck in this repository that
proves it: 91 slides, zero fit errors, no author anywhere in it, because the
manuscript was never written.

This is the step that gets skipped and it is the step that decides whether the
deck is any good. Prose written inside a build script, between two validator
error messages, is prose optimised to clear an error message. It comes out
correct, cited, legible and dead. There is a deck in this repository that proves
it: 91 slides, zero errors, no author anywhere in it, because the manuscript was
never written.

If someone who knows the subject cannot tell which sentences are yours, there is
nothing of you in it.

Also write `plan/DECK-PLAN.md`: ideas, slide-by-slide claim headlines, the
evidence for each, and the exit test. Headlines are claims, not topic labels. A
headline that could sit on a slide about any subject is not a headline.

### 5 · Blocks, then let the solver lay them out

Turn the manuscript into `Block` objects, wrap each in an `Atom`, and let
`slidi.solve` decide the slide breaks, the templates and the crops together:

```python
from slidi.solve import Atom, explain
print(explain([Atom(lede), Atom(fig, keep_with_previous=True), Atom(table)]))
```

`glue` is the extra cost of breaking before a block; `keep_with_previous`
forbids it. Those two numbers are how the manuscript's argument survives being
packed into slides.

If you want to place a single slide by hand instead, ask what fits rather than
choosing:

```python
from slidi.suggest import explain
print(explain([lede, table, note]))
```

It returns the templates that hold your content, ranked by fill. About 0.72 is
right. An empty result means the content does not fit any of the 28, which means
it is two slides.

### 6 · Validate until errors is zero

```bash
python3 decks/<name>/build.py
```

Errors block rendering and every one carries the numbers. Warnings are decisions.

**Emptiness is an error, not a warning.** A slide whose content fills under 58%
of its boxed area is rejected, and between 58% and 70% it is flagged. Too much
space on a slide is the most common complaint about a generated deck and the
easiest to ignore when it is only advice, so it is not advice.

The fix is never to shrink the boxes until the number passes. It is to say more,
or to move to a template whose boxes are smaller because it also carries a
figure. If a slide genuinely has three sentences in it, it is not a slide; it is
a sentence belonging to its neighbour.
A warning you accept must be written into `plan/DECK-PLAN.md` with the reason,
because an accepted warning that is not recorded reads as an oversight later.

### 7 · Check the prose

```bash
python3 scripts/slidi_slop.py decks/<name>/modules/*.md decks/<name>/plan/*.md decks/<name>/build.py
```

Zero hits before you render. A hit you cannot justify in one sentence is a
defect. Domain terms go in `.slopignore`, and a long `.slopignore` is an alibi.

### 8 · Verify the export without seeing it

The guide's last line is "render it and look at every slide". **If you have no
vision, that instruction is unavailable to you and you must not pretend
otherwise.** Do not claim you reviewed slides you cannot see. Run this instead:

```bash
cd decks/<name> && ./node_modules/.bin/slidev export --format pdf --output deck.pdf
cd - && python3 scripts/slidi_verify.py decks/<name>
```

It replaces the eye with arithmetic over pixels and the PDF text layer:

- page count against slide count, which catches a slide that failed to compile;
- blank pages;
- ink in the outer margin, which is what escaped content looks like;
- ink jammed against a slot's own bottom edge with more ink past it, which is
  clipping, checkable because the stylesheet is generated from the same
  rectangles the script reads back;
- markup printed as text, which is what happens when markdown reaches a raw HTML
  block: ` ``` `, `<p>`, `<span`, `<Kt`, `|---`;
- a required figure slot with no `<img>` emitted.

Also read the export log. Slidev reports a slide that failed to compile as one
console line and then exports a page anyway:

```bash
./node_modules/.bin/slidev export ... 2>&1 | grep -i "failed to load"
```

That line has twice been the only symptom of a slide that was completely broken.

Finally, read the extracted text of a few slides yourself:

```bash
pdftotext -f 6 -l 6 deck.pdf -
```

If the words are wrong, no pixel check will tell you. That part is still yours.

---

## What will go wrong, and what it means

| Symptom | Cause | Section |
|---|---|---|
| a slide renders empty, one console line during export | an angle bracket in prose parsed as a tag | 6.1a |
| backticks or pipes printed on the slide | markdown emitted inside a raw HTML block | 6.1a |
| a slide is torn in half | a blank line inside a raw HTML block ended it | 6.1b |
| content flush against the screen edge | padding on a container with absolutely positioned children | 2.3a |
| a figure paints over the text below it | a percentage height in an indefinite-height flex container | 2.3 |
| maths shows its own dollar signs | KaTeX only runs in markdown text nodes | 6.1 |
| the slide is 40% empty | the boxes are bigger than the content | GUIDE, dead space |

---

## The rules you will be tempted to break, and must not

1. **No figure you drew yourself.** Download the published one and cite it.
2. **Thousands of candidate sources, and no more than a third of the figures
   from any one work.**
3. **The design document comes before the build script.** Two paragraphs per
   slide, design and teaching, every slide, always.
4. **Zero validator errors before rendering.** Not "mostly zero".
5. **Zero slop hits before rendering.**
6. **Never claim you looked at slides you cannot see.** Run the verifier and say
   what it checked and what it cannot check.
7. **No agenda slide, no key-takeaways slide, no slide that is only a question,
   no three-bullet lists, no colour used for decoration.**
8. **Every number carries its source. Every citation was opened.** A citation you
   did not open is a fabrication, not a risk of one.

---

## When you are done

Report what the validator says, what the verifier checked, and what neither of
them can check. Say plainly that you did not see the slides if you did not. The
one thing that must never happen is a claim of review that did not occur, which
has happened in this repository before and is the reason this file exists.
