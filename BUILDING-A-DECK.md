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
| `python3 build.py` | steps 5 to 7 | the validator: fit, legibility, dead space, and the sequence rules |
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

### 2 · Evidence, before a word of prose

Find the figures first. Everything after this is shaped by what you found, which
is why finding it later means rewriting.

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

### 4 · The manuscript. Do not skip this.

**Write `plan/MANUSCRIPT.md` before you write any build script.** Two paragraphs
per slide: what is on the canvas, and what the presenter says while it is up.

This is the step that gets skipped and it is the step that decides whether the
deck is any good. Prose written inside a build script, between two validator
error messages, is prose optimised to clear an error message. It comes out
correct, cited, legible and dead. There is a deck in this repository that proves
it: 91 slides, zero errors, no author anywhere in it, because the manuscript was
never written.

While writing it, put something of yours in every idea. At least one slide per
idea must be a slide that could not have come from the reading:

- a failure you saw, with the date and what it cost;
- an opinion you will defend, and the reason;
- a number you measured yourself;
- something you tried that did not work.

If someone who knows the subject cannot tell which sentences are yours, there is
nothing of you in it.

Also write `plan/DECK-PLAN.md`: ideas, slide-by-slide claim headlines, the
evidence for each, and the exit test. Headlines are claims, not topic labels. A
headline that could sit on a slide about any subject is not a headline.

### 5 · Blocks, then ask what fits

Turn the manuscript into `Block` objects. Then **do not choose a template**:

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
2. **No more than a third of the figures from one work.**
3. **The manuscript comes before the build script.** Always.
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
