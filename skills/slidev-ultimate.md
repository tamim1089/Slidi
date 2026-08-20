---
name: slidev-ultimate
description: >
  Build serious technical slide decks in Slidev: IEEE and conference register, dense with
  real information, illustrated with figures taken from published sources rather than drawn
  by hand, typeset with real LaTeX, and verified by rendering every slide rather than by
  trusting the source. Carries the complete failure catalogue observed while building real
  decks, the CSS that makes the failures impossible, the Vue components that survive contact
  with Slidev's markdown pipeline, and the measurement scripts that catch clipping, overlap
  and blank slides before an audience does. Use whenever the task is to produce slides, a
  deck, a lecture, a talk, a defence, or a technical presentation of any kind.
---

# Slidev Ultimate

This document exists because a deck was built badly four times in a row, and each rebuild
found a class of defect the previous one had not. Everything here is recovered from those
failures. Nothing in it is style preference presented as law; where a rule is taste, it says
so.

## The prime directive

> A slide is evidence with a claim written above it. If the claim cannot be falsified, it is
> a topic label. If the evidence was drawn by the author to illustrate the claim rather than
> taken from a source that establishes it, it is decoration. Neither belongs in a technical
> deck.

Every rule below is a corollary. When two rules conflict, return to that sentence.

---

# Part 1 · The four failures that generate most of the rules

These are not hypothetical. Each was committed, shipped, and caught only by looking at a
rendered slide at full resolution.

## 1.1 Drawing a figure that already exists

The largest failure by a wide margin, and the most expensive.

A deck about elliptic curves was built with a hand-written Vue component that drew a curve
and placed three labelled points on it. The points were placed by eye. They were not on the
curve. When that was fixed by solving the group law, the sum and the third intersection were
drawn in each other's positions, so the figure asserted the reflection ran the wrong way.
Two rebuilds, both wrong, to produce a worse version of a figure that already existed,
correct and typeset, in a freely downloadable textbook.

**The rule.** Before drawing anything, search the sources. Run a figure extractor across
every PDF in the project, grep the caption slugs for the concept, and only draw when the
search returns nothing.

```bash
# extract every figure from every source, captions become filenames
python3 pdf_figure_extractor.py papers/ -o figs --dpi 300 --include-tables -j 6

# then search before you draw
ls figs/*.png | grep -iE "elliptic|curve|pairing|torsion"
ls figs/*.png | grep -iE "sigma|schnorr|fiat|simulator|commitment"
ls figs/*.png | grep -iE "runtime|timing|benchmark|comparison|cost"
```

Open-access textbooks worth extracting before any cryptography, systems or maths deck:

| Source | Contains |
|---|---|
| Boneh & Shoup, *A Graduate Course in Applied Cryptography* | Schnorr, Sigma protocols, NIZK simulators, block cipher internals, MAC constructions |
| Thaler, *Proofs, Arguments, and Zero-Knowledge* | Fiat-Shamir, GKR, sum-check, measured proof-system comparisons |
| Costello, *Pairings for Beginners* | Elliptic curve addition and doubling, torsion structure, all four pairing types, Miller's algorithm, curve parameter tables |
| Any IACR ePrint on the topic | protocol figures, security games, measured benchmark plots |
| The system's own paper | its architecture diagram, its sequence diagrams, its comparison table |

**Why the hand-drawn version is worse in every dimension.** It is less accurate, because you
are re-deriving something the source already got right. It is uncited, so it carries no
authority. It costs hours. And it is not evidence: Garner, Alley and Wolfe (2012) found that
almost half of research slides carry no visual evidence at all, and a labelled rounded
rectangle is not visual evidence. It is a word in a box.

**The one legitimate exception.** Draw when the figure is about *your* system and no
published figure of it exists. Even then, look for the nearest published analogue and adapt
it, so the audience gets the benefit of a shape they have seen before.

## 1.2 Sparse slides mistaken for rigorous ones

"Leave 45% of the canvas empty" is a ceiling on clutter. It is not a target to hit.

A deck was built with three rounded rectangles and a caption on each 980×552 canvas, and it
read as a marketing deck rather than a technical one, because that is what low information
density signals to a technical audience. Density of *information* is the goal. Whitespace is
what is left over after the information is placed well, not a design element to be added.

**The rule.** A slide carries as much information as it can while staying legible from the
back of the room. If a slide has one figure, one sentence, and half a canvas of white, it is
not restrained. It is unfinished.

**The counter-rule, which is equally real.** MIT's NSE CommKit worked examples say "mostly
visual content ... plenty of white space and little text", and they are right too. The
resolution is that **the visual carries the density and the prose does not**. A slide should
be dense with *evidence* and sparse with *sentences*. Long prose belongs in the presenter
notes, which is where the CommKit explicitly puts it.

```
WRONG: four paragraphs of prose and a small figure
WRONG: one small figure, one sentence, half a canvas of white
RIGHT: a large figure, two short paragraphs beside it, a data table beneath,
       and four more paragraphs in the notes where the presenter reads them
```

## 1.3 Verifying by thumbnail

A deck of 177 slides was reviewed by building contact sheets at 40 dots per inch and
declaring "I rendered every slide and looked at every one". At 40dpi, clipped text,
overlapping labels, a struck-through bar chart and a box hanging off the right edge of the
canvas are all invisible. Every one of those was present.

**The rule.** Contact sheets are for rhythm and nothing else. Verification means rendering at
100dpi or higher and reading the slide. If the deck is too long to read every slide, the deck
is too long.

**The mechanical check that catches what eyes miss**, and which should run on every build:

```python
#!/usr/bin/env python3
"""Detect clipped, blank and overlapping slides in an exported deck."""
from PIL import Image
import glob, os, sys

def audit(pngdir):
    clipped, blank = [], []
    for f in sorted(glob.glob(f'{pngdir}/s-*.png')):
        im = Image.open(f).convert('L')
        w, h = im.size
        name = os.path.basename(f)

        # blank: almost no ink anywhere
        thumb = list(im.resize((160, 90)).getdata())
        if len([v for v in thumb if v < 200]) < 60:
            blank.append(name); continue

        # clipped: ink in the band just above the bottom margin, where a
        # correctly-fitted slide has none. Skip the reference strip itself.
        band = list(im.crop((0, h - 34, w, h - 26)).getdata())
        if len([v for v in band if v < 170]) > w * 0.02:
            clipped.append(name)
    return clipped, blank

if __name__ == '__main__':
    c, b = audit(sys.argv[1])
    print(f'clipped: {len(c)} {c}')
    print(f'blank:   {len(b)} {b}')
    sys.exit(1 if (c or b) else 0)
```

Wire it into the build so a clipped slide fails the build:

```bash
npx slidev export --format pdf --output deck.pdf --timeout 150000
rm -rf /tmp/px && mkdir /tmp/px
pdftoppm -png -r 100 deck.pdf /tmp/px/s
python3 scripts/pixel_audit.py /tmp/px || { echo "FIX THE CLIPPING"; exit 1; }
```

## 1.4 Geometry authored by eye

Points placed on a curve by guessing sit off the curve. A chord drawn between two points
that were guessed does not pass through either. A reflection drawn without computing the
reflection points the wrong way.

**The rule.** If a figure asserts a mathematical relationship, compute the coordinates from
the relationship and assert the result before rendering.

```python
# verify the group law before trusting any figure that draws it
import math
a, b = -2, 3
f  = lambda x: x**3 + a*x + b
up = lambda x: math.sqrt(f(x))

def add(x1, x2=None, dbl=False):
    y1 = up(x1)
    if dbl: x2, y2, lam = x1, y1, (3*x1*x1 + a) / (2*y1)
    else:   y2 = up(x2); lam = (y2 - y1) / (x2 - x1)
    x3 = lam*lam - x1 - x2
    y3 = lam*(x1 - x3) - y1
    assert abs(y3**2 - f(x3)) < 1e-9, "sum is not on the curve"
    return (x3, y3)          # this is P+Q; the third intersection is (x3, -y3)

print(add(-1.6, 0.0))        # (1.63, -2.02) — verified on-curve
```

Note the comment on the return: the group law's `y3` **is the sum**, already reflected. The
third intersection is its negation. Getting that backwards is the second bug from §1.1 and
it is easy to make because both points look plausible.

---

# Part 2 · The canvas contract

## 2.1 Geometry

Slidev's default canvas is 980 × 552 px. A PowerPoint widescreen slide is 960 × 540 pt.
Within 2%, **one Slidev pixel is one PowerPoint point**, which makes every typographic rule
written for projection directly portable.

```yaml
---
canvasWidth: 980
aspectRatio: 16/9
---
```

Consequences:

- A 24pt projection body floor is a 24px rule. It is large. That is correct for a lecture
  theatre and wrong for a deck read at a laptop; decide which artefact you are making before
  choosing.
- The canvas does not negotiate. Content that does not fit is clipped, silently, because the
  layout has `overflow: hidden`. There is no scrollbar to warn you.
- Reserve the bottom ~30px for the reference strip. Body content must stop above it.

## 2.2 The fit discipline

**The single most common Slidev defect is content overflowing the canvas.** It happens
silently and it is invisible in the source. The fix is structural, not a matter of trimming
until it happens to fit.

Make the slide body a flex column and decide explicitly which element yields:

```css
.slidev-layout {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
  padding: 26px 42px 30px 42px;   /* bottom pad reserves the reference strip */
}

.slidev-layout h1     { flex: 0 0 auto; }   /* never shrinks */
.slidev-layout p      { flex: 0 0 auto; }
.slidev-layout table  { flex: 0 0 auto; }
.fig-row              { flex: 0 1 auto; min-height: 0; }  /* the figure yields */
```

A shrunk figure is still readable. Clipped text is not. So the figure is the element allowed
to give way, always.

## 2.3 The percentage-height trap

This is worth its own section because it caused three separate rebuilds.

```css
/* CATASTROPHIC. Do not do this. */
.fig-row { flex: 1 1 auto; min-height: 0; }
.fig-row img { max-height: 100%; }
```

An `<img>` with `max-height: 100%` inside a flex item whose height is **indefinite** resolves
its percentage against `auto`. The browser therefore renders the image at its natural size,
and because the parent has `min-height: 0`, the image paints straight over whatever follows
it. The symptom is a figure sitting on top of a table, which looks like a z-index problem and
is not.

```css
/* CORRECT. Concrete caps only, and the figure clips its own overflow. */
.fig-row figure { overflow: hidden; }
.fig-row img    { max-height: 244px; max-width: 100%; height: auto;
                  object-fit: contain; display: block; }

/* and a smaller cap when the slide also carries a table */
.fig-row.withtable img { max-height: 150px; }
```

**Rule: never use a percentage height on a figure in a flex layout.** Pick the pixel value by
rendering and measuring, and give slides that carry both a figure and a table their own
smaller cap.

## 2.3a The padding-box trap

The sibling of the percentage-height trap, and it is quieter because nothing
overflows and nothing looks obviously wrong. The content simply sits against the
edge of the screen.

```css
/* The padding here does nothing at all. */
.slide { position: relative; padding: 26px 42px; }
.slide .box { position: absolute; left: 0; top: 0; }
```

An absolutely positioned element resolves `left`, `top`, `right` and `bottom`
against its nearest positioned ancestor's **padding box** — the rectangle that
*includes* the padding area. So `left: 0` lands on the border edge, outside the
padding, and the 42px margin you thought you set is skipped.

It bites hardest in a generated layout, because the numbers in the stylesheet
and the numbers in whatever computed them then disagree by exactly the padding,
and the disagreement is invisible in code review.

Two fixes, and only one of them is good:

```css
/* Adequate: inset each box by the margin. Now the margin is written twice. */
.slide .box { left: 42px; top: 26px; }
```

```python
# Better: put the margin in the coordinates, once, where they are computed.
def px(self, m):
    return (m.pad_x + int(self.x * m.content_w),
            m.pad_y_top + int(self.y * m.content_h), ...)
```

If a layout's geometry is generated, the generator owns the margin and the
container gets no padding at all. One source, no drift.

## 2.4 Choosing the caps by measurement

Do not guess. Render, measure, adjust, repeat until the clip count is zero.

```bash
for cap in 300 270 244 220 200; do
  sed -i "s/max-height: [0-9]*px; max-width: 100%/max-height: ${cap}px; max-width: 100%/" styles/index.css
  npx slidev export --format pdf --output /tmp/t.pdf --timeout 150000 >/dev/null 2>&1
  rm -rf /tmp/px && mkdir /tmp/px && pdftoppm -png -r 100 /tmp/t.pdf /tmp/px/s
  echo -n "cap ${cap}px -> "; python3 scripts/pixel_audit.py /tmp/px | head -1
done
```

The largest cap with zero clipping is the right one. Anything smaller wastes legibility.

---

# Part 3 · Typography

## 3.1 Match the body face to the figures

If every figure in the deck is a LaTeX extraction set in Computer Modern or Times, a sans
body face reads as pasted-in, because it is. The page and the figures should look like parts
of the same document.

```css
:root {
  /* the figures are LaTeX serif, so the body is serif */
  --serif: "Source Serif 4", "Charter", "Bitstream Charter", Georgia, serif;
  /* one sans, for headlines and table headers only */
  --sans:  "Source Sans 3", "Helvetica Neue", Arial, sans-serif;
  /* one mono, for identifiers and literals */
  --mono:  "JetBrains Mono", "SF Mono", Menlo, Consolas, monospace;
}
.slidev-layout    { font-family: var(--serif); }
.slidev-layout h1 { font-family: var(--sans); }
```

The inverse also holds: if the figures are all screenshots of a modern UI, a sans body is
right and a serif body will look archaic. Match the register of the evidence.

## 3.2 Never set body text in all capitals

Uppercase runs read as marketing. They are also measurably slower to read, because word-shape
recognition depends on ascenders and descenders that capitals do not have.

```css
/* WRONG — the default many themes ship with */
th { text-transform: uppercase; letter-spacing: 0.08em; }

/* RIGHT */
th { text-transform: none; letter-spacing: 0; font-size: 12px; }
```

The same applies to eyebrow labels, section tags, and any `CHECKPOINT` / `SECTION` / `PART`
marker. If a label needs to recede, make it smaller and greyer. Do not shout it quietly.

## 3.3 The type scale, and how to pick it

A scale that works on a 980×552 canvas carrying a figure, prose and a table:

| Element | Size | Notes |
|---|---|---|
| headline | 24–26px sans, 600 | one sentence, ≤ 14 words, never a topic label |
| body prose | 17–18px serif | 1.35–1.40 line height |
| figure-side note | 16–17px | the column beside a figure |
| table body | 14.5–15px | tabular numerals |
| table header | 12px sans, sentence case | never uppercase |
| code | 13.5–14px mono | 1.4 line height exactly |
| callout labels | 11.5px sans | above an annotated term |
| reference strip | 10–11px sans | pinned to the bottom margin |

This is a *dense* scale for a deck read at a metre or projected in a small room. For a large
lecture theatre, raise everything by ~4px and expect the slide count to roughly double.

## 3.4 Tabular numerals

Any column of digits must align. One CSS property does it and it is forgotten constantly:

```css
table { font-variant-numeric: tabular-nums; }
```

Without it, `2.638` and `34.311` have different widths and a cost table looks broken.

---

# Part 4 · Colour

## 4.1 The budget

Base ink, one highlight, one hairline grey. That is the entire palette for a technical deck.

```css
:root {
  --ink:   #14161a;   /* body */
  --mute:  #5b6470;   /* captions, secondary, table headers */
  --rule:  #c8cdd4;   /* hairlines only, never text */
  --hl:    #A81A1A;   /* ONE highlight, key term only */
  --paper: #ffffff;
}
```

`#A81A1A` rather than a brighter red because it passes WCAG AAA as text on white at 7.4:1. A
vivid red fails, and the rule beats the aesthetic.

## 4.2 One highlight per slide, on the key term

```html
<!-- RIGHT: one term, the one the sentence turns on -->
<p>Classified <span class="hl">Required</span>, not Addressable, so there is no
documented-alternative escape route.</p>

<!-- WRONG: colour as emphasis-in-general -->
<p><span class="hl">Classified Required</span>, not Addressable, so there is
<span class="hl">no escape route</span> and the entity is
<span class="hl">non-compliant</span>.</p>
```

If two things on a slide are highlighted, neither is.

## 4.3 What colour must never do

- Never fill a container. A tinted panel is decoration; margin separates just as well.
- Never colour a border to indicate a category. Position and grouping do that.
- Never distinguish five series by hue. Label the series directly on the mark.
- Never recolour a historical state. Dim it to 30% opacity and leave it where it was, because
  position carries meaning and re-scanning costs more than the dimming saves.
- Never use a colour on a title. The title is already the most prominent element.

## 4.4 The one case for a reversed slide

There is essentially none in a technical deck. A dark title slide followed by forty-six white
ones announces a template. If a section break is genuinely needed, the presenter's sentence
is the section break; a canvas containing four words and nothing else is a slide the audience
has to sit through for no return.

---

# Part 5 · Figures

## 5.1 Sourcing

Order of preference, strictly:

1. **The figure from the paper that establishes the claim.** Cited, correct, and it carries
   the authority of the source.
2. **The figure from a textbook that teaches the concept.** Same, and usually drawn better
   than a paper figure because it was drawn to teach.
3. **A measured plot you produced from your own data.** Real evidence, and yours.
4. **A schematic you draw, only when 1–3 return nothing**, and only for your own system.

## 5.2 Extraction

```bash
# figures land with their captions as filenames, which makes them greppable
python3 pdf_figure_extractor.py papers/*.pdf -o figs --dpi 300 --include-tables -j 6

# classify what came out before choosing
python3 - <<'PY'
import os, re, collections
d = 'figs'
fs = [f for f in os.listdir(d) if f.endswith('.png')]
topics = {
  'protocol':   r'protocol|handshake|sequence|flow|exchange',
  'measured':   r'time|runtime|cost|benchmark|performance|throughput|latency',
  'structure':  r'curve|torsion|group|lattice|tree|graph|topology',
  'games':      r'unforge|security.?game|ideal.?functional|oracle|indistinguish',
}
for t, pat in topics.items():
    hits = [f for f in fs if re.search(pat, f, re.I)]
    print(f'{t:10} {len(hits):4}')
PY
```

**Security-game figures are almost never useful on a slide.** They are dense pseudo-code
written for a reader with a pen. Extract them, then do not use them.

## 5.3 Captions steal the figure's width

A caption set inside the `<figure>` element constrains the figure's layout box, and in a
two-column row that means the image is scaled down to fit the caption's line length. On a
deck built this way, a full-page architecture diagram rendered at 180px wide beside a caption
that ran three lines.

**The fix: one tiny reference strip pinned to the bottom margin of the slide.**

```css
.refs {
  position: absolute; left: 42px; right: 42px; bottom: 9px;
  font-family: var(--sans); font-size: 10px; line-height: 1.3;
  color: var(--mute);
}
.refs sup { font-size: 8.5px; padding-right: 2px; }
```

```html
<div class="fig-row">
  <figure><img src="/figs/schnorr.png" alt=""/></figure>
  <div class="fig-note"><p>…</p></div>
</div>

<div class="refs">Boneh &amp; Shoup, Fig. 19.1: Schnorr's identification protocol.</div>
```

With two or more figures on a slide, number them:

```html
<div class="refs">
  <sup>1</sup>Costello, Fig. 2.6: elliptic curve doubling. &nbsp;·&nbsp;
  <sup>2</sup>Costello, Fig. 2.9: the points on E over F₁₁.
</div>
```

This is also the correct register: a reference in an IEEE paper is small, set in the running
face, and lives at the foot of the column. It does not sit under the figure in italics taking
up three lines.

## 5.4 Figure legibility

An extracted figure whose internal text is 4pt at the source scale will be illegible at any
size a slide can offer. MIT's CommKit is explicit about this: figures must be *optimised for
presentation*, meaning larger axis labels and thicker lines, and their worked before/after
example replaces a dense paper figure with a redrawn schematic.

That conflicts with §5.1's preference for published figures, and the resolution is:

- **Use the published figure when it is legible at slide scale.** Protocol diagrams,
  curve constructions and small tables usually are.
- **Do not use it when it is not.** A nine-panel figure with 4pt annotations is unusable;
  crop to the one panel that matters, or replot from the underlying numbers if you have them.
- **Crop rather than shrink.** A cropped region at full size beats a whole figure at 30%.

```bash
# crop a single panel out of a multi-panel extraction
convert figs/fig-004-multipanel.png -crop 640x480+0+0 +repage figs/panel-a.png
```

## 5.5 Figure layout patterns

Three patterns cover nearly everything.

**Figure with a note column.** The default.

```html
<div class="fig-row">
  <figure><img src="/figs/x.png" alt=""/></figure>
  <div class="fig-note">
    <p>What the figure shows, in one short paragraph.</p>
    <p>What follows from it, in a second.</p>
  </div>
</div>
```

```css
.fig-row  { display: flex; gap: 22px; align-items: flex-start;
            flex: 0 1 auto; min-height: 0; margin-bottom: 8px; }
.fig-row figure   { margin: 0; overflow: hidden; flex: 0 1 auto; max-width: 58%; }
.fig-row img      { max-height: 244px; max-width: 100%; object-fit: contain; display: block; }
.fig-row .fig-note{ flex: 1 1 0; min-width: 230px; overflow: hidden; }
```

**Figure, note, and a data table beneath.** The densest useful pattern, and the one that
carries the most information per canvas.

```html
<div class="fig-row withtable">
  <figure><img src="/figs/timings.png" alt=""/></figure>
  <div class="fig-note"><p>…</p></div>
</div>

| Operation | Count | Cost |
|---|---|---|
| pairings | 2 | 5.276 ms |
| scalar multiplications | 10 | 2.979 ms |

<div class="refs">…</div>
```

**Full-bleed figure.** When the figure is the whole argument.

```html
<div class="fig-full"><img src="/figs/big.png" alt=""/></div>
<p>One sentence that says what to look at.</p>
<div class="refs">…</div>
```

```css
.fig-full     { flex: 1 1 auto; min-height: 0; display: flex;
                align-items: center; justify-content: center; }
.fig-full img { max-height: 380px; max-width: 94%; object-fit: contain; }
```

---

# Part 6 · Mathematics

## 6.1 The trap that eats every deck

**Slidev renders `$...$` and `$$...$$` only in markdown text nodes.** Maths written inside a
raw HTML block — a `<div>`, a `<p>`, an SVG `<text>` — is never seen by the markdown pipeline
and renders as literal source. The audience sees `$$\lambda=\frac{y_2-y_1}{x_2-x_1}$$` on the
screen.

This produces the complaint "the math is broken", and it is not KaTeX failing. It is maths
that KaTeX was never given.

```html
<!-- BROKEN: never rendered, shows as literal source -->
<div class="fig-note">
  <p>$$\lambda = \frac{y_2 - y_1}{x_2 - x_1}$$</p>
</div>

<!-- BROKEN: SVG text cannot host KaTeX at all -->
<text x="20" y="40">The pairing check balances because $r$ cancels.</text>
```

## 6.1a It is not only maths: markdown does not run in raw HTML at all

The rule underneath 6.1 is broader than KaTeX, and stating it narrowly costs a
rebuild later. **Inside a raw HTML block, the markdown renderer does not run.**
Everything it would have transformed stays as source:

```html
<div class="panel">

| Operation | Count | Cost     |     <!-- prints its own pipe characters -->
|---|---|---|
| pairings  | 2     | 5.276 ms |

- a list item                            <!-- prints the hyphen -->
**bold**                                 <!-- prints the asterisks -->
$e(A, B)$                                <!-- prints the dollars -->
</div>
```

The table one is the nastiest, because a markdown table degrades into a single
run-on paragraph of pipes and dashes that still *looks* like content at
thumbnail size. It is caught only by reading the slide.

The rule for anything that generates slide bodies: **emit HTML, never markdown.**
A generator that emits `<table><thead><tr><th>…` works everywhere, gets the
stylesheet applied to it, and cannot be broken by a change in the markdown
pipeline. A generator that emits pipes works only at the top level of a
markdown file, which is exactly where a generated layout never puts it.

And if authors need to write maths inside that content, route every string
through one function that converts `$…$` spans into the KaTeX component before
it reaches the page. Then maths works in prose, in table cells, in figure
captions and in annotation labels, and nobody has to remember any of this.

## 6.1b The blank line that closes the block

A raw HTML block in markdown ends at the first blank line. That is the whole
rule, and it produces a failure that looks nothing like its cause.

```html
<div class="note">
  <p>The commitment is fixed before the challenge exists.</p>

  <p>Reusing that randomness gives two equations in two unknowns.</p>
</div>
```

The blank line closes the HTML block. Markdown resumes on the next line, which
is indented four spaces, so markdown reads it as an **indented code block**. The
slide shows, in a monospaced box with a rule down its left side:

```
<p>Reusing that randomness gives two equations in two unknowns.</p>
```

The first paragraph is fine. The second prints its own tags. Nothing errors,
the build succeeds, and at thumbnail size it looks like a slide with a code
sample on it.

Two habits kill this permanently:

- **Never put a blank line inside a raw HTML block.** Join paragraphs with a
  single newline. `<p>` is already a block element; the blank line was buying
  nothing.
- **Indent nested HTML by two spaces, not four.** Four is the indented-code
  threshold, so a two-space indent means that even if markdown does get a chance
  to re-parse a line, it cannot turn it into a code block.

The general shape, across 6.1, 6.1a and 6.1b: markdown and raw HTML share one
document, markdown is always looking for an excuse to take a line back, and
every excuse it has is whitespace.

## 6.2 The fix: render KaTeX in a component

```vue
<!-- components/Kt.vue -->
<script setup>
import katex from 'katex'
import 'katex/dist/katex.min.css'
import { computed } from 'vue'
const p = defineProps({ f: String, block: Boolean })
const html = computed(() =>
  katex.renderToString(p.f ?? '', {
    displayMode: !!p.block, throwOnError: false, strict: false,
  })
)
</script>
<template><span v-html="html" :class="block ? 'kt-block' : 'kt-inline'"/></template>
<style scoped>
.kt-inline :deep(.katex) { font-size: 1.02em; }
.kt-block  { display: block; margin: 6px 0; }
</style>
```

Then maths works anywhere, including inside raw HTML:

```html
<div class="fig-note">
  <p>Verification: <Kt f="g^{z} = t\cdot y^{c}"/>, since
  <Kt f="g^{r+cx} = g^{r}(g^{x})^{c}"/>.</p>
  <Kt block f="\lambda=\frac{y_2-y_1}{x_2-x_1},\quad x_3=\lambda^2-x_1-x_2"/>
</div>
```

## 6.3 The escaping trap inside the component

A Vue attribute is parsed before the component sees it. Doubling backslashes to "escape"
them is wrong and produces `lambda` where `\lambda` was meant:

```html
<!-- WRONG: renders the word "lambda" -->
<Kt f="\\lambda=\\frac{a}{b}"/>

<!-- RIGHT: single backslashes -->
<Kt f="\lambda=\frac{a}{b}"/>
```

If a script generates these, do not run a generic escaper over the expression. Write it out
literally and test one rendered slide before generating the rest.

## 6.4 Never write ASCII pseudo-maths

```html
<!-- WRONG: this is what "broken math" looks like even when it renders -->
<p>Verification: <code>g^z = t·y^c</code>, since <code>g^(r+cx) = g^r·(g^x)^c</code>.</p>

<!-- RIGHT -->
<p>Verification: <Kt f="g^{z} = t\cdot y^{c}"/>, since
<Kt f="g^{r+cx} = g^{r}(g^{x})^{c}"/>.</p>
```

Superscripts written as `^`, subscripts as `_`, and multiplication as `·` in a monospace font
are a signal that the author did not typeset the mathematics. In a paper defence that signal
is expensive.

## 6.5 Annotate an equation rather than explaining it in prose

MIT's CommKit worked example takes a dense integral and adds callout boxes naming each term.
That is strictly better than a paragraph beneath saying the same thing, because the label
sits next to the symbol it labels and the eye does not have to shuttle.

```html
<Kt block f="e\big(A,\ X\cdot g_2^{\,e}\big) \;=\; e\big(B,\ g_2\big)"/>

<div class="ann">
  <div><b>A</b> the signature element, one G₁ point, 48 bytes</div>
  <div><b>X = g₂ˣ</b> the issuer public key, from the ledger</div>
  <div><b>e</b> a fresh per-signature scalar</div>
  <div><b>B</b> the commitment to every attribute</div>
</div>
```

```css
.ann { display: flex; flex-wrap: wrap; gap: 4px 24px; margin: 4px 0 6px 0;
       width: 100%; flex: 0 0 auto; }
.ann > div { font-size: 14px; line-height: 1.3; max-width: 32ch; }
.ann b { font-family: var(--sans); font-size: 11.5px; font-weight: 600;
         color: var(--mute); display: block; }
```

## 6.6 Alignment

Multi-line derivations align on the relational operator, always:

```html
<Kt block f="\begin{aligned}
  A^{x+e} &= B \\
  e\big(A^{x+e},\,g_2\big) &= e(B,\,g_2) \\
  e\big(A,\,g_2^{x}g_2^{e}\big) &= e\big(A,\,X g_2^{e}\big)
\end{aligned}"/>
```

Three steps maximum on one canvas. A longer derivation is a sequence of slides or a handout.

---

# Part 7 · Tables

## 7.1 A table is evidence

An auditor that treats "figure or equation" as the only evidence will flag a table-only slide
as unproven. That auditor is wrong. A table of measured numbers is among the strongest
evidence a slide can carry, and for comparative claims it is stronger than any figure.

```python
# in the deck auditor
has_evidence = bool(re.search(r'<img|\$\$|<Kt |```|^\|.*\|.*\|', body, re.M))
```

## 7.2 The table style that reads as a paper and not as a spreadsheet

```css
.slidev-layout table {
  border-collapse: collapse; width: 100%;
  font-size: 14.5px; margin: 6px 0 8px 0;
  font-variant-numeric: tabular-nums;
}
.slidev-layout th {
  font-family: var(--sans); font-size: 12px; font-weight: 600;
  text-transform: none; letter-spacing: 0;
  color: var(--mute); text-align: left;
  padding: 0 14px 3px 0; border-bottom: 1px solid var(--ink);
}
.slidev-layout td {
  padding: 3px 14px 3px 0; border-bottom: 1px solid #eceef1;
  vertical-align: top;
}
.slidev-layout tr:last-child td { border-bottom: 1px solid var(--rule); }
```

Three horizontal rules total: one under the header, hairlines between rows, one under the
last row. No vertical rules. No zebra striping. No fills. This is the booktabs convention and
it is what a reader of technical literature expects.

## 7.3 Cell text must not wrap

A cell that wraps to two lines doubles the row height, and four such rows overflow the canvas.
The fix is shorter cells, not smaller type.

```
BEFORE, wraps, four rows do not fit:
| Patient | insurer or primary provider | any treating facility | active coverage, expiry | plan number, diagnosis history |

AFTER, one line each, all four rows fit:
| Patient | insurer | any facility | coverage | plan no. |
```

Write the table, render it, and shorten any cell that wraps. Every time.

## 7.4 Twelve live cells

Past roughly twelve cells carrying values, a table stops being read and starts being
gestured at. If the data genuinely needs more, it is a handout or an appendix slide the
presenter skips.

## 7.5 Put the caveat inside the table

A footnote qualifying a number is read after the number has already landed. Put it in the
table body where it is read with the number:

```
| June 2025 takedown | Charged figure |
|---|---|
| Defendants charged | 324 |
| Total intended loss alleged | $14.6bn |
```

Then say "these are charging figures, not adjudicated recovery" out loud, before anyone asks.

---

# Part 8 · Slide structure

## 8.1 The headline is a claim

| Banned | Required |
|---|---|
| Introduction | The query is the leak |
| Background | Issued once, verified at every encounter |
| Results | A pairing costs 2.638 ms; a field multiply costs 34 ns |
| Related Work | The healthcare literature protects patients, not providers |
| Conclusion | Reference 23 is Shamir 1979, where reference 24 is meant |
| Our Approach | Only the emergency path carries a sealed identity |

Test: can the headline be false? If not, it is a label. Rewrite it until a reviewer could
disagree with it.

Length: aim for 8–12 words, hard cap at two display lines. The assertion rule and the
seven-word rule genuinely conflict, because a claim needs a subject and a verb; when they
conflict, the claim wins and the word count gives way.

## 8.2 Slides that must not exist

**The section divider.** Four words on a dark canvas. The audience sits through it for no
return, and the section transition is the presenter's sentence, not a slide.

**The blank recovery canvas.** Defensible in a teaching deck where a pause is being enforced,
indefensible in a conference talk where every slide is a slide the chair is timing.

**The standalone question.** A large question alone on a canvas is a marketing beat. Put the
question in the presenter notes and let the presenter ask it while the evidence stays up.

```python
# fold every standalone-question canvas into the previous slide's notes
if title.endswith('?') and not has_evidence:
    note = "ASK THE ROOM: " + title
    prev = out[-1]
    out[-1] = (prev.replace('<!--', '<!--\n' + note + '\n', 1) if '<!--' in prev
               else prev.rstrip() + '\n\n<!--\n' + note + '\n-->\n')
    continue
```

**The agenda.** Nobody has ever recalled an agenda slide. Start on content.

**The thank-you slide.** The last thing the audience sees during questions should be the
result, not the word "Thanks".

## 8.3 Where the prose goes

MIT's CommKit is explicit: text on the slide is a *prompt*, and the elaboration belongs in
the presenter's notes, "to reduce the temptation to look at the slides instead of engaging
with the audience".

Two body paragraphs on the canvas is the working maximum. Everything else moves:

```python
# move surplus prose into the notes automatically
paras = re.findall(r'^<p>.*?</p>\s*$', slide, re.S | re.M)
if len(paras) > 2:
    for p in paras[2:]:
        slide = slide.replace(p, '', 1)
    spoken = ' '.join(re.sub(r'<[^>]+>', '', p) for p in paras[2:])
    slide += f'\n\n<!--\nSPOKEN, not on the slide:\n{spoken}\n-->\n'
```

## 8.4 The slide count is an output

Never fix the slide count in advance. It falls out of the material once each slide carries
one claim and the evidence for it. A deck that was 177 sparse slides became 46 dense ones
carrying strictly more information, because three sparse slides were one real slide.

If a slide overflows, the first question is whether it is two slides. Splitting is almost
always better than shrinking the type.

---

# Part 9 · Slidev mechanics

## 9.1 Project layout

```
deck/
  slides.md            headmatter + src: imports, nothing else
  modules/
    m0-problem.md      one module per file, 5–12 slides
    m1-primitive.md
  components/
    Kt.vue             KaTeX anywhere
    Fx.vue             shared SVG viewport, if you must draw
  layouts/
    title.vue
  styles/index.css     the whole visual contract
  public/figs/         only the figures actually used
  audit.py             rule checker
  package.json
```

## 9.2 Headmatter

```yaml
---
theme: default
title: …
canvasWidth: 980
aspectRatio: 16/9
highlighter: shiki
lineNumbers: true
transition: none          # motion is dead time in a technical talk
mdc: true
fonts:
  serif: Source Serif 4
  sans:  Source Sans 3
  mono:  JetBrains Mono
---
```

## 9.3 Module imports

```markdown
---
src: ./modules/m0-problem.md
---

---
src: ./modules/m1-primitive.md
---
```

## 9.4 The frontmatter-splitting trap

A naive `content.split('\n---\n')` treats per-slide frontmatter as slide separators, because
frontmatter is delimited by the same token. The result is that `layout: checkpoint` becomes
its own chunk and renders as a blank slide, while the slide it belonged to loses its layout.

```python
def slides_of(path):
    """Split correctly: a --- followed only by key: value lines and another
    --- is frontmatter, not a separator."""
    lines = open(path).read().split('\n')
    fenced, incode = set(), False
    for i, l in enumerate(lines):
        if l.startswith('```'): incode = not incode
        if incode: fenced.add(i)
    seps = [i for i, l in enumerate(lines) if l.strip() == '---' and i not in fenced]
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
```

Also note: fenced code blocks contain `---` in some languages. Mask them first or the split
tears a code block in half.

## 9.5 Quotes inside Vue bindings

A double quote inside a double-quoted attribute closes the attribute and the build fails with
an unhelpful "Unterminated string constant".

```html
<!-- BREAKS THE BUILD -->
<Stack :cells="[{label:'the class is labelled "BLS12-381"'}]"/>

<!-- WORKS -->
<Stack :cells="[{label:'the class is labelled “BLS12-381”'}]"/>
```

Scan for it before every build:

```bash
python3 - <<'PY'
import re, glob
for f in glob.glob('modules/*.md'):
    for i, l in enumerate(open(f), 1):
        for s in re.findall(r"'([^'\n]*)'", l):
            if '"' in s: print(f'{f}:{i} {l.strip()[:100]}')
PY
```

## 9.6 Export

```bash
npm i -D playwright-chromium            # required, and not installed by default
npx slidev export --format pdf --output deck.pdf --timeout 150000
```

The timeout matters: a deck with many web fonts and images will exceed the default and
export a partially-rendered file without an obvious error.

## 9.7 Speaker notes

An HTML comment at the end of a slide is its note. Write them properly; they are half the
deliverable, and in this discipline they carry the elaboration the slide deliberately omits.

```markdown
<!--
What the presenter says. History, the argument underneath, the connection back
to slide 12, the objection to pre-empt.

ASK THE ROOM: the question that used to be a slide.
-->
```

---

# Part 10 · The verification pipeline

Nothing ships without all four of these passing.

## 10.1 Source audit

```python
BANNED_TITLES = [r'^introduction', r'^overview', r'^background$', r'^results$',
                 r'^conclusion$', r'^agenda$', r'^outline$', r'^related work$',
                 r'^our approach$', r'^future work$', r'^thank']
BANNED_PROSE  = ["as you can see", "this slide shows", "it is important to note",
                 "in today's fast-paced", "let's explore", "delve into",
                 "plays a pivotal role", "harness the power", "in conclusion"]
AI_VOCAB      = ["delve", "underscore", "showcase", "pivotal", "crucial", "robust",
                 "tapestry", "testament", "vibrant", "meticulous", "intricate",
                 "seamless", "holistic", "leverage", "realm", "boasts"]
```

Checks: every slide has a headline; every headline is a claim; every slide has evidence;
no banned language; no headline over 14 words; no all-caps runs; no em dashes if the deck
bans them; no `$` outside a markdown text node.

## 10.2 Build

```bash
npx slidev build --out dist          # fails on component and template errors
```

## 10.3 Pixel audit

Clipping, blanks and overlap, from §1.3. This is the pass that catches what source analysis
cannot, and it is the one most often skipped.

## 10.4 Read every slide

At 100dpi, in batches of six or eight, and actually read them. If the deck is too long for
this, the deck is too long.

```bash
pdftoppm -png -r 100 deck.pdf /tmp/r/s
cd /tmp/r && for i in 0 1 2 3 4 5; do
  st=$((i*8+1))
  mapfile -t f < <(ls s-*.png | sed -n "${st},$((st+7))p")
  [ ${#f[@]} -eq 0 ] && continue
  montage "${f[@]}" -tile 2x4 -geometry +4+4 -background gray35 /tmp/sheet$i.png
done
```

---

# Part 11 · The mistake catalogue

Grouped by where they bite. Every one of these has been committed.

## 11.1 Sourcing and evidence

1. Drawing a diagram that exists, correct and typeset, in a downloaded source.
2. Drawing a diagram before searching the extracted figures at all.
3. Using a security-game figure as a teaching object.
4. Using a nine-panel figure where one panel was the point.
5. Shrinking an illegible figure instead of cropping it.
6. Pasting a figure whose internal type is 4pt at source scale.
7. Citing a vendor blog post where the primary paper exists.
8. Citing a paper for a claim it does not make.
9. Presenting a hand-placed point as though it were computed.
10. Presenting an illustrative distribution as though it were measured.
11. Omitting the source of a number that carries an argument.
12. Reporting a charging figure as an adjudicated one.
13. Using a screenshot of documentation instead of retyping the lines.
14. Using an icon in place of the mechanism it stands for.
15. Using a padlock for encryption, a cloud for a network, a gear for processing.
16. Claiming novelty without stating the search boundary.
17. Writing "first" anywhere without an exhaustive search behind it.
18. Comparing against a strawman rather than the strongest alternative.
19. Omitting the honest counterargument to your own design.
20. Presenting a benchmark from a mock implementation as a measurement.

## 11.2 Layout and fit

21. `max-height: 100%` on an image in an indefinite-height flex container.
22. `min-height: 0` on a flex item containing an unconstrained image.
23. Letting a figure and a table compete for the same vertical space.
24. Not reserving bottom padding for the reference strip.
25. Trimming type size instead of splitting an overloaded slide.
26. Fixing overflow on one slide and not re-measuring the rest.
27. Table cells that wrap to two lines.
28. A five-row table under a figure with no height cap on the figure.
29. Absolute pixel positioning for anything other than the reference strip.
30. A caption inside `<figure>` constraining the image's layout box.
31. Text columns narrower than about 22 characters.
32. A note column with `min-width` unset, collapsing to one word per line.
33. Content that reaches the bottom edge, silently clipped by `overflow: hidden`.
34. An SVG viewBox narrower than the content placed inside it.
35. Elements placed past the viewBox width and clipped at the canvas edge.
36. Arrowheads floating near a border rather than terminating on it.
37. Labels that overlap the thing they label.
38. Two figures on one slide with no numbering in the reference strip.
39. A full-bleed figure with a caption competing for the same space.
40. Building contact sheets and calling it verification.

## 11.3 Typography

41. All-caps table headers.
42. All-caps eyebrow labels: `CHECKPOINT`, `SECTION`, `PART`.
43. Letter-spaced capitals used as an accent.
44. A sans body face beside LaTeX serif figures.
45. Three or more type families.
46. A script or display face anywhere in a technical deck.
47. Body text below 16px on a 980px canvas.
48. Headline below 22px, where the hierarchy collapses.
49. Headlines over two display lines.
50. Justified body text.
51. Mono line height other than 1.4.
52. Missing `font-variant-numeric: tabular-nums` on a numeric column.
53. Curly quotes in code, straight quotes in prose, inconsistently.
54. A rule under the title.
55. Underlined headings.
56. Bold used for emphasis-in-general rather than for execution keywords.
57. Italics for emphasis where a highlight colour was already doing that job.
58. Line length past about 110 characters.
59. Line length under about 40 characters in a body column.
60. Widow lines left at the top of a text column.

## 11.4 Colour

61. A dark title slide followed by light content slides.
62. Colour used to distinguish more than two categories.
63. Two highlighted terms on one slide.
64. A highlight colour that fails WCAG AAA as text.
65. Tinted panel fills behind text.
66. Coloured borders indicating category.
67. Accent stripes under headings.
68. Gradients of any kind.
69. Drop shadows of any kind.
70. Recolouring a historical state instead of dimming it.
71. Colour on a title.
72. Saturated cyan text on a light field.
73. Red used for anything other than the one thing that matters.
74. Green and red as the only distinction, for a colourblind audience.
75. A palette that was not checked on a projector.

## 11.5 Mathematics

76. `$...$` inside a raw HTML block, silently unrendered.
77. `$...$` inside an SVG `<text>`, which can never render.
78. Doubled backslashes inside a Vue attribute, stripping the control sequences.
79. ASCII pseudo-maths: `g^z = t·y^c` in a monospace span.
80. Unicode superscripts and subscripts standing in for real notation.
81. Improvised Unicode operators where a LaTeX macro exists.
82. Equation variables that do not match the code variables beside them.
83. Notation that diverges from the paper the audience will read next.
84. A derivation longer than three steps on one canvas.
85. Multi-line equations not aligned on the relational operator.
86. Variable definitions on a different slide from the equation.
87. An equation with no adjacent executable line or worked value.
88. Fractions set so small the numerator and denominator merge on a projector.
89. Matrices set as text rather than as cells that can be marked.
90. A general form with every subscript where the operational core was the point.

## 11.6 Prose

91. Em dashes as default punctuation.
92. "Not just X, but Y" and every other negative parallelism.
93. Participle tails: "…, underscoring the importance of…".
94. "It is important to note that", "It is worth noting that".
95. "In today's fast-paced", "In the ever-evolving landscape of".
96. Rule-of-three with synonyms: "clear, concise, and comprehensible".
97. Significance inflation: "the entire trick", "the whole game".
98. Hedges that blur a boundary: "generally", "typically", "arguably".
99. A summary slide restating what was just said.
100. A sentence on the slide that the presenter is about to say verbatim.
101. Four paragraphs where the slide needed two and the notes needed the rest.
102. Explaining a term in prose where a callout beside the symbol would do.
103. Meta-commentary: "as you can see", "this slide shows".
104. Apologising for a topic's difficulty.
105. Writing a speaker note that argues a rule should be broken.

## 11.7 Structure

106. A section divider carrying four words.
107. A blank canvas used as a pause in a conference talk.
108. A standalone question on an otherwise empty slide.
109. An agenda slide.
110. A thank-you slide.
111. A slide whose only content restates its own headline.
112. A topic-label headline.
113. A headline that is a question, where the claim was available.
114. Fixing the slide count before writing the content.
115. Keeping a slide because deleting it would lower the count.
116. Bullet lists longer than three items.
117. Nested bullets.
118. A fifteen-item grid, with a note explaining why it is an exception.
119. Two adjacent slides making the same claim.
120. Two nearly identical diagrams differing by one element.

## 11.8 Process

121. Reviewing at 40dpi.
122. Claiming to have read every slide after reviewing thumbnails.
123. Fixing a symptom on one slide without finding the class of defect.
124. Not re-running the pixel audit after a CSS change.
125. Changing a global type scale to fix one slide.
126. Not testing one rendered slide before generating fifty by script.
127. Running a generic escaper over LaTeX.
128. Splitting markdown on `---` without handling frontmatter.
129. Splitting markdown on `---` without masking fenced code.
130. Shipping without an artifact-review pass on any code shown.

---

# Part 12 · The do-list

Short, imperative, checkable.

## 12.1 Before writing a slide

1. Write the exit test: what the audience must do unaided afterwards.
2. Write the claim spine: every headline, in order, before any layout.
3. Merge adjacent claims that are the same claim.
4. Delete any claim with no evidence available.
5. Download every source the deck will cite.
6. Extract every figure from every source.
7. Classify the extractions by topic.
8. Assign a figure to each claim, from the extractions.
9. Note which claims still have no figure and decide: table, equation, or cut.
10. Write the manuscript: two paragraphs per slide, canvas and spoken.
11. Decide projection or read-alone, and set the type floor accordingly.
12. Decide the register: does the body face match the figures.
13. Fix the palette: ink, one highlight, one hairline.
14. Fix the figure caps by measurement, not by guess.
15. Build one slide end to end and render it before building the rest.

## 12.2 While writing

16. One claim per canvas.
17. Headline is a sentence that can be false.
18. Bold the load-bearing phrase in the headline, at most one.
19. Evidence directly under the claim, nothing between.
20. At most two body paragraphs; the rest to notes.
21. Labels adjacent to their targets.
22. Definitions under their equation, never on another slide.
23. Numbers with their units and their source.
24. Every cost claim paired with a measurement.
25. Every measurement paired with the machine it ran on.
26. Every citation in the reference strip, tiny, at the bottom.
27. Numbered references when a slide carries more than one figure.
28. Table cells short enough not to wrap.
29. Tabular numerals on every numeric column.
30. Caveats inside the table, not in a footnote.
31. Real LaTeX for every expression, through the component.
32. Code that runs as written, with real output in the comments.
33. Ten lines of live code maximum.
34. Line numbers on every code block.
35. The honest counterargument stated, not omitted.
36. The search boundary stated wherever novelty is claimed.
37. Confidence stated explicitly where it is not high.
38. Weaknesses at the end of the section that proposes the thing.
39. Presenter notes carrying history, connection and the objection to pre-empt.
40. Questions in the notes, not on a canvas of their own.

## 12.3 Before shipping

41. Run the source audit; zero errors.
42. Run the build; zero component errors.
43. Export at full timeout.
44. Render every slide at 100dpi.
45. Run the pixel audit; zero clipped, zero blank.
46. Read every slide.
47. Check every figure is legible at slide scale.
48. Check every equation rendered rather than printed as source.
49. Check no table cell wrapped.
50. Check the reference strip on every slide that has a figure.
51. Grep for banned prose.
52. Grep for `$` inside HTML blocks.
53. Grep for doubled backslashes inside component attributes.
54. Grep for double quotes inside single-quoted Vue binding strings.
55. Check the deck opens in a viewer other than the one you built with.

---

# Part 13 · Working code

## 13.1 The stylesheet, complete

```css
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono:wght@400&display=swap');

:root {
  --ink: #14161a; --mute: #5b6470; --rule: #c8cdd4;
  --hl: #A81A1A;  --paper: #ffffff;
  --serif: "Source Serif 4", Charter, Georgia, serif;
  --sans:  "Source Sans 3", "Helvetica Neue", Arial, sans-serif;
  --mono:  "JetBrains Mono", Menlo, Consolas, monospace;
}

.slidev-layout {
  font-family: var(--serif); color: var(--ink); background: var(--paper);
  display: flex; flex-direction: column; height: 100%; overflow: hidden;
  padding: 26px 42px 30px 42px;
  font-size: 17px; line-height: 1.38; text-align: left;
  -webkit-font-smoothing: antialiased;
}

.slidev-layout h1 {
  font-family: var(--sans); font-size: 24px; font-weight: 600;
  line-height: 1.2; margin: 0 0 12px 0; max-width: 72ch;
  border: 0 !important; flex: 0 0 auto;
}
.slidev-layout p { flex: 0 0 auto; margin: 0 0 7px 0; max-width: 108ch; }
.hl { color: var(--hl); font-weight: 600; }

.slidev-layout table {
  border-collapse: collapse; width: 100%; flex: 0 0 auto;
  font-size: 14.5px; margin: 6px 0 8px 0; font-variant-numeric: tabular-nums;
}
.slidev-layout th {
  font-family: var(--sans); font-size: 12px; font-weight: 600;
  text-transform: none; color: var(--mute); text-align: left;
  padding: 0 14px 3px 0; border-bottom: 1px solid var(--ink);
}
.slidev-layout td { padding: 3px 14px 3px 0; border-bottom: 1px solid #eceef1;
                    vertical-align: top; }
.slidev-layout tr:last-child td { border-bottom: 1px solid var(--rule); }

.fig-row { display: flex; gap: 22px; align-items: flex-start;
           flex: 0 1 auto; min-height: 0; margin-bottom: 8px; }
.fig-row figure { margin: 0; overflow: hidden; flex: 0 1 auto; max-width: 58%; }
.fig-row img { max-height: 244px; max-width: 100%; height: auto;
               object-fit: contain; display: block; }
.fig-row .fig-note { flex: 1 1 0; min-width: 230px; overflow: hidden; }
.fig-note p { font-size: 16px; margin-bottom: 7px; }
.fig-row.withtable img { max-height: 150px; }

.fig-full { flex: 1 1 auto; min-height: 0; display: flex;
            align-items: center; justify-content: center; }
.fig-full img { max-height: 380px; max-width: 94%; object-fit: contain; }

.refs { position: absolute; left: 42px; right: 42px; bottom: 9px;
        font-family: var(--sans); font-size: 10px; line-height: 1.3;
        color: var(--mute); }
.refs sup { font-size: 8.5px; padding-right: 2px; }

.ann { display: flex; flex-wrap: wrap; gap: 4px 24px; margin: 4px 0 6px 0;
       width: 100%; flex: 0 0 auto; }
.ann > div { font-size: 14px; line-height: 1.3; max-width: 32ch; }
.ann b { font-family: var(--sans); font-size: 11.5px; font-weight: 600;
         color: var(--mute); display: block; }

.slidev-layout pre { background: #fff; border: 0; border-left: 2px solid var(--ink);
  border-radius: 0; padding: 5px 0 5px 13px; margin: 6px 0;
  font-size: 13.5px; line-height: 1.42; overflow-x: hidden; flex: 0 0 auto; }

.title-slide { justify-content: center; }
.title-slide h1 { font-family: var(--serif); font-size: 34px; max-width: 30ch; }
.title-slide .sub { font-size: 15px; color: var(--mute); font-family: var(--sans); }

* { text-shadow: none !important; }
.slidev-layout, .slidev-layout * { box-shadow: none !important; }
.slidev-page, .slidev-layout { transition: none !important; animation: none !important; }
```

## 13.2 The auditor, complete

```python
#!/usr/bin/env python3
import re, sys, glob, os

BANNED_TITLES = [r'^introduction', r'^overview of', r'^background$', r'^results$',
                 r'^conclusion$', r'^agenda$', r'^outline$', r'^related work$',
                 r'^our approach$', r'^future work$', r'^thank']
BANNED_PROSE  = ["as you can see", "this slide shows", "it is important to note",
                 "in today's fast-paced", "let's explore", "plays a pivotal role",
                 "harness the power", "in conclusion", "in summary"]
AI_VOCAB = ["delve", "underscore", "showcase", "pivotal", "crucial", "robust",
            "tapestry", "testament", "vibrant", "meticulous", "intricate",
            "seamless", "holistic", "leverage", "realm", "boasts"]
WEAK = ["generally", "typically", "arguably", "somewhat", "fairly"]

def slides_of(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    fenced, incode = set(), False
    for i, l in enumerate(lines):
        if l.startswith('```'): incode = not incode
        if incode: fenced.add(i)
    seps = [i for i, l in enumerate(lines) if l.strip() == '---' and i not in fenced]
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

errors, warns = [], []
n = figured = noted = 0
heads = []

for f in sorted(glob.glob('modules/*.md')):
    for s in slides_of(f):
        n += 1
        loc = f'{os.path.basename(f)} #{n}'
        body = re.sub(r'<!--.*?-->', '', s, flags=re.S)
        prose = re.sub(r'<[^>]+>', ' ', body).lower()

        h = re.search(r'^#\s+(.+)$', body, re.M)
        if not h:
            errors.append(f'{loc}: no headline')
        else:
            t = h.group(1).strip(); heads.append(len(t.split()))
            for p in BANNED_TITLES:
                if re.search(p, t.lower()): errors.append(f'{loc}: topic label {t!r}')
            if len(t.split()) > 14: warns.append(f'{loc}: headline {len(t.split())} words')

        if not re.search(r'<img|\$\$|<Kt |```|^\|.*\|.*\|', body, re.M):
            errors.append(f'{loc}: no evidence')
        else:
            figured += 1

        for p in BANNED_PROSE:
            if p in prose: errors.append(f'{loc}: banned prose {p!r}')
        for w in AI_VOCAB:
            if re.search(r'\b' + w, prose): warns.append(f'{loc}: ai-vocab {w!r}')
        for w in WEAK:
            if re.search(r'\b' + w + r'\b', prose): warns.append(f'{loc}: weak {w!r}')
        if re.search(r'[A-Z]{4,}\s+[A-Z]{4,}', re.sub(r'<[^>]+>', ' ', body)):
            warns.append(f'{loc}: all-caps run')
        if '—' in prose: warns.append(f'{loc}: em dash')
        if '<!--' in s: noted += 1

print(f'slides {n}  evidence {figured}  notes {noted}  '
      f'mean headline {sum(heads)/max(1,len(heads)):.1f}  max {max(heads) if heads else 0}')
print(f'\nERRORS ({len(errors)})');  [print(' ✗', e) for e in errors]
print(f'\nWARNINGS ({len(warns)})'); [print(' ·', w) for w in warns[:40]]
sys.exit(1 if errors else 0)
```

## 13.3 The whole pipeline

```bash
#!/usr/bin/env bash
set -e
cd deck

python3 audit.py                                   # 1. source
npx slidev build --out /tmp/dist >/dev/null        # 2. build
npx slidev export --format pdf --output ../deck.pdf --timeout 150000

rm -rf /tmp/px && mkdir /tmp/px                    # 3. pixels
pdftoppm -png -r 100 ../deck.pdf /tmp/px/s
python3 scripts/pixel_audit.py /tmp/px

cd /tmp/px && for i in $(seq 0 20); do             # 4. read them
  st=$((i*8+1))
  mapfile -t f < <(ls s-*.png | sed -n "${st},$((st+7))p")
  [ ${#f[@]} -eq 0 ] && break
  montage "${f[@]}" -tile 2x4 -geometry +4+4 -background gray35 /tmp/sheet$i.png
done
echo "now open /tmp/sheet*.png and read every slide"
```

---

# Part 14 · The slide pattern library

Twelve patterns cover almost every technical slide. Each gives the shape, the code, when to
reach for it, and the way it fails.

## 14.1 Claim with published figure and note column

The workhorse. Roughly half of a good technical deck is this pattern.

```markdown
# Special soundness makes it a proof of knowledge

<div class="fig-row">
  <figure><img src="/figs/sigma-exec.png" alt=""/></figure>
  <div class="fig-note">
    <p><span class="hl">Two accepting transcripts</span> on the same commitment with
    different challenges yield the witness outright:</p>
    <Kt block f="z_1 = r + c_1x,\quad z_2 = r + c_2x"/>
    <Kt block f="\Rightarrow\ x = (z_1 - z_2)/(c_1 - c_2)"/>
    <p>An extractor that can rewind the prover therefore recovers x.</p>
  </div>
</div>

<p>This two-line derivation is the operational content of the phrase "proof of knowledge",
and it is routinely skipped in applied presentations.</p>

<div class="refs">Boneh &amp; Shoup, Fig. 19.5: execution of a Sigma protocol.</div>
```

**Reach for it when** a published figure establishes the claim and one paragraph draws the
consequence.

**It fails when** the note column is given no `min-width` and collapses to one word per line,
or when the figure has no height cap and paints over the closing paragraph.

## 14.2 Claim with figure and data table

The densest pattern that stays legible, and the best one for a cost or comparison argument.

```markdown
# A pairing costs 2.638 ms; a field multiplication costs 34 nanoseconds

<div class="fig-row withtable">
  <figure><img src="/figs/bls12381-ops.png" alt=""/></figure>
  <div class="fig-note">
    <Kt block f="\frac{2.638\times10^{-3}}{34.311\times10^{-9}} = 76{,}884"/>
    <p>One pairing is roughly <span class="hl">seventy-seven thousand</span> field
    multiplications, and about nine G₁ scalar multiplications.</p>
  </div>
</div>

| BBS+ verification, ten attributes | Count | Cost |
|---|---|---|
| pairings | 2 | 5.276 ms |
| G₁ scalar multiplications | 10 | 2.979 ms |
| **total** | | **≈ 8.27 ms** |

<div class="refs">Doerner et al., IACR ePrint 2023/602, Table 1. BLS12-381.</div>
```

**Reach for it when** the figure is the source and the table is your derivation from it.

**It fails when** the figure keeps its default height cap. Use `.withtable`.

## 14.3 Pure table

For comparative claims where no figure is better than the table.

```markdown
# Four schemas, one key pair, and one field that cannot be hidden

| Class | Attribute vector | Disclosed by default |
|---|---|---|
| Patient | DID, plan ID, coverage, tier, expiry, index | coverage, expiry, index |
| Clinician | DID, licence no., specialty, status, issuer, expiry, index | specialty, status, expiry, index |

<p>Two columns are structural rather than semantic…</p>
```

**Reach for it when** the relationships are categorical. A diagram of four boxes carries less
than four rows do.

**It fails when** cells wrap. Shorten the cells.

## 14.4 Equation with term callouts

```markdown
# The scheme, as the literature writes it

<Kt block f="e\big(A,\ X\cdot g_2^{\,e}\big) \;=\; e\big(B,\ g_2\big)"/>

<div class="ann">
  <div><b>A</b> the signature element, one G₁ point, 48 bytes</div>
  <div><b>X = g₂ˣ</b> the issuer public key, from the ledger</div>
  <div><b>e</b> a fresh per-signature scalar</div>
  <div><b>B</b> the commitment to every attribute</div>
</div>

<p>Note the shape of the exponent <Kt f="1/(x+e)"/>; it becomes the obstacle
to threshold issuance.</p>
```

**Reach for it** instead of a paragraph explaining an equation. The label sits beside the
symbol and the eye does not shuttle.

**It fails when** the callouts sit inside a `fig-row` that is already full. Put `.ann` after
the row, full width.

## 14.5 Two-column comparison

```markdown
# Unforgeability and hiding rest on different assumptions

<div class="fig-row">
  <div class="fig-note" style="max-width:48%">
    <p><b>Unforgeability ← q-SDH.</b> …</p>
  </div>
  <div class="fig-note">
    <p><b>Hiding ← the commitment.</b> …</p>
  </div>
</div>

<p>Neither property implies the other…</p>
```

**It fails when** the two columns are given equal width and read as a template. Asymmetric
widths look considered; exact halves look generated.

## 14.6 Live code with real output

```markdown
# Square and multiply makes the forward direction logarithmic

```python
def power(g, x, p):
    r = 1
    while x:
        if x & 1: r = r * g % p   # bit set: fold g in
        g = g * g % p             # square regardless
        x >>= 1
    return r

power(7, 23, 1000003)             # 5 squarings, 4 multiplies -> 458330
```

<p>Exponent 23 is <code>10111</code> in binary. Five bits, so five iterations.</p>
```

Rules: ten lines maximum, imports stripped, line numbers on, real output in the comment, and
it must run as written.

## 14.7 Full-bleed figure

```markdown
# Circuit proving cost scales with the computation

<div class="fig-full"><img src="/figs/proof-systems.png" alt=""/></div>

<p>The axes carry the argument: prover time against statement size, rising for every
general-purpose system on the plot.</p>

<div class="refs">Thaler, Fig. 3: apples-to-apples comparison of realized proof systems.</div>
```

## 14.8 Two figures, numbered

```markdown
# Doubling uses the tangent, and doubling is what actually runs

<div class="fig-row">
  <figure><img src="/figs/ec-double.png" alt=""/></figure>
  <div class="fig-note"><Kt block f="\lambda=\frac{3x_1^{2}+a}{2y_1}"/><p>…</p></div>
</div>

<div class="fig-row">
  <figure><img src="/figs/ec-f11.png" alt=""/></figure>
  <div class="fig-note"><p>…</p></div>
</div>

<div class="refs">
  <sup>1</sup>Costello, Fig. 2.6: elliptic curve doubling. &nbsp;·&nbsp;
  <sup>2</sup>Costello, Fig. 2.9: the points on E over F₁₁.
</div>
```

**It fails when** both rows keep the default cap and the second one is clipped. Halve both.

## 14.9 The measured-result slide

```markdown
# The circom prototype holds the only honest measurement

| Groth16 over Poseidon, 100 iterations, i5-1135G7 | Value |
|---|---|
| proof generation, mean | 89.4 ms |
| proof generation, p95 | 98.3 ms |
| verification, mean | 12.5 ms |
| peak resident set | 369.9 MB |

<p>A reproducible circuit-based baseline, and the correct reference point for…</p>
```

Always name the machine, the iteration count and the percentile. A mean without a p95 hides
the tail; a number without a machine is not a measurement.

## 14.10 The regulation or specification slide

```markdown
# Two Required controls that this design cannot satisfy simultaneously

| Control | 45 CFR | Classification | Satisfiable here |
|---|---|---|---|
| Emergency access procedure | 164.312(a)(2)(ii) | Required | yes |
| Audit controls | 164.312(b) | Required | no |

<p><b>45 CFR 164.312(a)(2)(ii).</b> "Establish (and implement as needed) procedures for
obtaining necessary electronic protected health information during an emergency."
Classified <span class="hl">Required</span>, not Addressable.</p>
```

Quote verbatim. A compliance reviewer checks wording, and a paraphrase reads as a summary of
something you did not open.

## 14.11 The prior-work slide

```markdown
# Nothing published conditions the opening on a holder-invoked emergency

| Prior work | Provides | Not this because |
|---|---|---|
| PAPR, ePrint 2023/137 | auditable authority-led opening | authority-led, retroactive |
| Traceable creds, ePrint 2025/126 | hardware-bound tracing | no emergency condition |

<p>Searched: IACR ePrint, arXiv, applied security. Not searched exhaustively: JAMIA and
IEEE JBHI, where a counterexample is most likely to sit.</p>
```

The last paragraph is not modesty. It is what protects the claim from someone who knows a
paper the search missed.

## 14.12 The weaknesses slide

```markdown
# Where this is exposed, stated before a reviewer states it

| Exposure | Severity | Mitigation |
|---|---|---|
| verifiable encryption cost, unmeasured | blocks the claim | measure on the emergency path |
| false lockout at the rate limit | harms patients | committee-issued top-up shares |

<p><b>The cost is unmeasured.</b> If it turns out to be 400 ms that is still acceptable for
an emergency path, but it has to be reported rather than buried.</p>
```

Ending a section on its weaknesses is what makes it a result rather than a pitch.

---

# Part 15 · Figure recipes by subject

When the search genuinely returns nothing and you must draw, these are the canonical shapes.
Draw them as inline SVG in a component with a shared viewport, never as absolute-positioned
HTML.

## 15.1 Cryptography and security

| Claim shape | Figure |
|---|---|
| protocol exchange | two lifelines, numbered horizontal arrows, message contents in mono on each arrow |
| exploit path | architecture as plain boxes first, then the path as numbered arrows crossing boundaries |
| trust boundary | one solid rectangle enclosing the trusted set, crossing arrows marked where they pierce it |
| plaintext against ciphertext | two mono blocks, identical width and line count, so position compares |
| key hierarchy | a tree, parent above child, with the derivation function on each edge |
| memory or buffer | a vertical column of byte cells, boundary drawn solid, the overflow crossing it |
| delegation chain | source, intermediary, verifier, with both links drawn and both required |

Never a padlock. Never a shield. Never a hooded figure.

## 15.2 Mathematics

| Claim shape | Figure |
|---|---|
| a group operation | the construction that defines it, drawn on the actual objects |
| a transformation | the same grid before and after, with basis vectors marked in both |
| a bound or limit | the curve with the asymptote drawn and labelled on the curve |
| a distribution | the density, paired with the line of code that samples it |
| a complexity crossover | two curves on one axis pair with the crossing point marked and its n labelled |
| modular arithmetic | a clock face, the target position marked, the wrap drawn as an arc |

## 15.3 Systems

| Claim shape | Figure |
|---|---|
| architecture | boxes and directed edges, one colour, no icons |
| a sequence | lifelines with numbered messages, time downward |
| a state machine | states as circles, transitions labelled with their trigger |
| a pipeline | left to right, one stage per box, the bottleneck marked |
| a measurement | the plot, axes labelled with units, the feature annotated on the line |

## 15.4 Anti-patterns for any figure

- A diagram with a legend. If it needs a legend the labels are in the wrong place.
- An icon standing in for a mechanism.
- Colour distinguishing five categories.
- 3-D anything, which distorts the quantity being compared.
- A figure that illustrates the headline rather than establishing it. The test: cover the
  headline. Does the figure still make the argument?

---

# Part 16 · Register and audience

## 16.1 Deciding the register

Three questions, answered before slide one, because everything downstream depends on them.

**Projected or read alone?** Projection means a 24px body floor and a presenter carrying the
elaboration. A read-alone deck means a 17px floor and the slide carrying more. Most course
decks are secretly read-alone. Decide explicitly.

**Novice or practitioner?** Scaffolding — worked traces, integrated labels, step-by-step
reveals — helps novices and measurably hurts experts. This is the expertise-reversal effect.
For a senior audience, cut the traces and hand them the problem.

**What is the exit test?** Write the list of things the learner must do unaided before writing
slide one. Every slide serves an item on that list or it is cut.

## 16.2 The conference talk

- Twelve to twenty slides for a twenty-minute slot, not forty.
- The contribution on screen by minute three.
- No agenda, no outline, no roadmap.
- Every slide carries a figure or a table, because the audience is deciding whether to read
  the paper and the evidence is what decides them.
- The last slide is the result, because it is up during questions.

## 16.3 The thesis defence

- Longer, denser, and the committee will stop you on any slide.
- Every number sourced on the slide, because you will be asked where it came from.
- The weaknesses slide is not optional and should be yours rather than theirs.
- Appendix slides after the last slide, for the questions you expect. Do not walk them.

## 16.4 The lecture

- Scaffolding stays on.
- Retrieval matters more than coverage: questions the audience answers, not slides they read.
- Pauses are content. In a lecture a blank canvas is defensible; in a conference talk it is
  not.
- One idea per slide, and the slide count rises accordingly.

## 16.5 The internal technical review

- Density above all; this audience reads faster than you present.
- Put the decision on the first slide and the argument after it.
- Tables over figures, because the argument is usually comparative.
- Speaker notes matter less; the deck will be read asynchronously.

---

# Part 17 · Troubleshooting

Symptom, cause, fix.

## 17.1 "The maths is broken"

**Symptom.** `$$\lambda=\frac{a}{b}$$` appears on screen as literal text.

**Cause.** The expression is inside a raw HTML block, which the markdown pipeline never
processes.

**Fix.** Move it to markdown level, or render it with the `Kt` component. §6.2.

**Symptom.** The expression renders but shows `lambda` where `\lambda` was meant.

**Cause.** Doubled backslashes inside a Vue attribute.

**Fix.** Single backslashes. §6.3.

## 17.2 "Things are overlapping"

**Symptom.** A figure sits on top of a table or a paragraph.

**Cause.** Percentage height on an image inside an indefinite-height flex container. §2.3.

**Fix.** Concrete pixel cap, `overflow: hidden` on the figure.

**Symptom.** Text overlaps text.

**Cause.** Two absolutely-positioned elements, or an SVG whose content exceeds its viewBox.

**Fix.** Remove absolute positioning; widen the viewBox to match the content width.

## 17.3 "The slide is cut off"

**Symptom.** A sentence ends mid-word at the bottom edge.

**Cause.** Content taller than 552px, silently clipped by `overflow: hidden`.

**Fix.** In order of preference: split the slide; move a paragraph to the notes; shorten table
cells; reduce the figure cap. Reducing the global type scale is the last resort because it
costs legibility everywhere to fix one slide.

## 17.4 "The figure is tiny"

**Symptom.** A full-page architecture diagram renders at 180px wide.

**Cause.** A caption inside `<figure>` constraining the layout box, or a note column with no
`min-width` taking more than its share.

**Fix.** Move the caption to the reference strip. §5.3.

## 17.5 "The build fails with Unterminated string constant"

**Cause.** A double quote inside a double-quoted Vue binding.

**Fix.** Typographic quotes, or restructure the data out of the template. §9.5.

## 17.6 "There are blank slides"

**Cause.** A script split the markdown on `---` without handling frontmatter, orphaning
`layout: x` into its own chunk.

**Fix.** The frontmatter-aware splitter. §9.4. Then detect blanks with the pixel audit.

## 17.7 "It looks like a template"

Check, in order: a reversed title slide; all-caps labels; tinted panels; accent stripes;
rounded containers; icons; a divider slide; an agenda; more than two type families; more than
one highlight colour; equal-width columns; a rule under the title.

## 17.8 "It looks pasted together"

**Cause.** The body face does not match the figures.

**Fix.** Serif body for LaTeX figures. §3.1.

## 17.9 "The export is missing slides"

**Cause.** The default export timeout, exceeded by web fonts and large images.

**Fix.** `--timeout 150000`.

## 17.10 "The PDF is enormous"

**Cause.** 300dpi extractions embedded at full resolution.

**Fix.** Downsample the staged copies to what the slide actually uses:

```bash
for f in public/figs/*.png; do
  convert "$f" -resize 'x800>' -strip "$f"
done
```

---

# Part 18 · Worked example: rebuilding one bad slide

The original, which failed every test in this document:

```markdown
# Introduction to Elliptic Curves

<Fx :h="330">
  <EcCurve :x="40" :y="16" :w="360" :h="290"
    :pts="[{x:-1.6,y:1.24,label:'P'},{x:0.4,y:1.86,label:'Q'}]"/>
  <text x="470" y="70" class="b">Draw the line through P and Q.</text>
</Fx>

<div class="k-small k-mute">$y^{2} = x^{3} - 2x + 3$ over the reals.</div>
```

Six defects: a topic-label headline; a hand-drawn figure where a published one exists; points
placed by eye and not on the curve; text inside SVG where it cannot be styled or wrapped;
maths inside a raw div, unrendered; and no source.

The rebuild:

```markdown
# The chord rule turns a set of points into a group

<div class="fig-row">
  <figure><img src="/figs/ec-add.png" alt=""/></figure>
  <div class="fig-note">
    <p>The line through P and Q meets the curve at exactly one third point. Reflect it
    across the x-axis and call the result P + Q.</p>
    <p>Closure, associativity, identity and inverses all hold, so the point set under this
    rule is a group. Nothing else about the geometry is needed.</p>
    <Kt block f="\lambda=\frac{y_2-y_1}{x_2-x_1},\quad x_3=\lambda^2-x_1-x_2,\quad
                 y_3=\lambda(x_1-x_3)-y_1"/>
  </div>
</div>

<p>Forward is cheap and backward is not. Computing <Kt f="kP"/> from k costs about
<Kt f="\log k"/> doublings; recovering k has no known algorithm faster than roughly
<Kt f="\sqrt{q}"/> operations.</p>

<div class="refs">Costello, <i>Pairings for Beginners</i>, Fig. 2.5: elliptic curve addition.</div>

<!--
The formulas sit next to the picture on purpose. A student who sees only the geometry
cannot implement, and one who sees only the formulas cannot debug.

Say "assumption, heavily attacked since 1985" rather than "secure".
-->
```

Every defect closed: a claim headline; a published figure; correct geometry because it is
someone else's correct geometry; real typeset maths; a source in the reference strip; and
notes carrying what the presenter says.

---

# Part 19 · Quick reference card

```
CANVAS      980 × 552. 1px ≈ 1pt. Reserve 30px at the bottom for references.
FIT         flex column; h1/p/table flex 0 0 auto; figure yields; concrete px caps.
NEVER       max-height:% on an image in a flex container.
TYPE        serif body matching the figures; sans headline; mono identifiers.
            24-26 headline / 17-18 body / 14.5 table / 12 table header / 10 refs.
NEVER       all caps, anywhere.
COLOUR      ink, one highlight (#A81A1A), one hairline. Nothing else.
NEVER       tinted fills, accent stripes, gradients, shadows, reversed title slide.
FIGURES     published first, drawn last. Crop rather than shrink.
            Captions to the reference strip, never inside <figure>.
MATHS       <Kt f="..."/> everywhere. Single backslashes. Never ASCII pseudo-maths.
TABLES      booktabs rules only. tabular-nums. Cells must not wrap. ≤12 live cells.
SLIDES      claim headline, ≤14 words, falsifiable.
            evidence always. ≤2 body paragraphs. rest to notes.
NEVER       dividers, blank canvases, standalone questions, agendas, thank-yous.
COUNT       an output, never an input.
VERIFY      audit → build → export → pdftoppm 100dpi → pixel audit → read every slide.
NEVER       call a contact sheet verification.
```

---

# Part 20 · The long mistake catalogue, continued

Part 11 covered 130. These are the rest, grouped by the moment they occur.

## 20.1 While planning

131. Starting layout before the claim spine exists.
132. Writing the spine after building ten slides, so the ten do not fit it.
133. Choosing a slide count from the brief rather than from the material.
134. Padding to a count with dividers and blanks.
135. Cutting content to a count instead of splitting a section out.
136. Not writing the exit test, so no slide can be justified or cut.
137. Writing an exit test nobody could fail.
138. Planning modules of wildly uneven length without a reason.
139. Assuming the audience's level instead of asking.
140. Building one deck for two audiences.
141. Not deciding projection versus read-alone.
142. Not deciding who is presenting.
143. Building slides a different presenter cannot deliver.
144. Writing notes only for the slides that were hard.
145. Leaving the notes empty because the slide "speaks for itself".

## 20.2 While sourcing

146. Downloading nothing and writing from memory.
147. Downloading and then not extracting.
148. Extracting and then not looking at what came out.
149. Using the first matching figure rather than the best one.
150. Using a figure whose axes are not labelled.
151. Using a log-axis figure without saying it is log.
152. Using a figure from a paper you have not read past the abstract.
153. Misattributing a figure to the wrong author.
154. Citing a preprint number as though it were a venue.
155. Citing a venue for a paper that appeared elsewhere.
156. Citing the survey rather than the primary result.
157. Citing your own earlier slide as the source of a number.
158. Reusing a number across slides with two different values.
159. Rounding inconsistently between a table and the prose beside it.
160. Quoting a percentage without the denominator.

## 20.3 While writing prose

161. Writing the slide text first and the headline afterwards.
162. Writing a headline that summarises rather than claims.
163. Writing two headlines that make the same claim.
164. Writing a headline longer than the sentence it replaced.
165. Using the same opening construction on five consecutive slides.
166. Starting three paragraphs on one slide with "The".
167. Writing a paragraph that restates the figure caption.
168. Writing a paragraph the presenter will read aloud verbatim.
169. Explaining a symbol in prose when a callout was available.
170. Defining a term twice in one deck.
171. Introducing a term and never using it again.
172. Using a synonym on the slide for the word the presenter will say.
173. Switching notation between two slides.
174. Switching notation from the paper the audience will read.
175. Naming a person on one slide and "the author" on the next.

## 20.4 While laying out

176. Placing a figure before checking its aspect ratio.
177. Stretching a figure to fill a column.
178. Letting `object-fit: cover` crop a figure's axis labels away.
179. Centring a body column that every other slide left-aligns.
180. Changing the left margin between slides.
181. Moving a recurring element between slides.
182. Three parallel columns where two would do.
183. Equal-width columns for unequal content.
184. A note column too narrow for its longest word.
185. A figure column wider than 66% with text beside it.
186. Placing the reference strip inline instead of pinned.
187. Two reference strips on one slide.
188. A reference strip that wraps to three lines.
189. Placing a table above the figure it summarises.
190. Placing a caveat below the fold.

## 20.5 While rendering and checking

191. Exporting without installing `playwright-chromium` and stopping at the error.
192. Exporting with the default timeout and shipping a partial file.
193. Rendering at 40dpi.
194. Rendering only the slides you changed.
195. Checking overflow but not blanks.
196. Checking blanks but not overlap.
197. Running the pixel audit before the export finished.
198. Ignoring a single clipped slide because it was "nearly fine".
199. Fixing clipping by adding `overflow: visible`, which moves the problem off-canvas.
200. Fixing clipping by reducing the global font size.
201. Re-rendering without clearing the previous PNG directory.
202. Comparing against a stale PDF.
203. Declaring the deck finished without opening it in a viewer.
204. Opening it in the same browser that built it and nothing else.
205. Not checking the deck at the projector's aspect ratio.

## 20.6 In the content itself

206. Claiming a measurement that came from a mock.
207. Claiming novelty without a search.
208. Claiming a bound without the constant.
209. Claiming "faster" without the factor.
210. Claiming "secure" where "unbroken under attack since X" is what is true.
211. Presenting an assumption as a theorem.
212. Presenting a heuristic as an assumption.
213. Presenting a simulation as a deployment.
214. Presenting a single run as a benchmark.
215. Reporting a mean with no tail.
216. Reporting a tail with no mean.
217. Reporting a percentile without the sample size.
218. Comparing across machines without saying so.
219. Comparing across implementations without saying which.
220. Omitting the baseline entirely.

## 20.7 In delivery

221. Reading the slide.
222. Talking over a new code block instead of letting the room read it.
223. Saying a synonym for the word on screen.
224. Pointing at the wrong element while naming another.
225. Advancing before the figure has been looked at.
226. Apologising for a slide.
227. Apologising for the topic.
228. Announcing that a slide is important instead of showing why.
229. Saying "as you can see".
230. Skipping the weaknesses slide for time.

---

# Part 21 · The long do-list, continued

## 21.1 Sourcing

56. Download every paper the deck cites, not just the ones you quote.
57. Extract figures from all of them in one pass.
58. Keep the extraction directory; do not prune it.
59. Stage only the figures actually used into `public/figs`.
60. Rename staged figures to something readable at a glance.
61. Record which source each staged figure came from.
62. Check each figure's caption in the source before using it.
63. Check the figure number, because extraction can mislabel.
64. Read enough of the paper to know the figure means what you say.
65. Prefer the figure the authors chose to lead with.
66. Prefer a textbook figure over a paper figure for a teaching claim.
67. Prefer a paper figure over a textbook figure for a state-of-the-art claim.
68. Crop multi-panel figures to the panel that carries the claim.
69. Downsample staged figures to what the slide uses.
70. Keep a full-resolution copy outside the deck for the paper.

## 21.2 Building

71. Build one slide end to end before building fifty.
72. Render that slide before writing the next.
73. Set the figure cap by measurement before authoring content.
74. Write the reference strip at the same time as the figure.
75. Write the notes at the same time as the slide.
76. Keep modules to 5–12 slides so a file stays editable.
77. Keep one stylesheet; never inline CSS in a slide.
78. Keep one component per figure type, parameterised.
79. Never absolutely position content.
80. Never use a fixed height on a text container.
81. Give every text column a `min-width`.
82. Give every figure a concrete `max-height`.
83. Give figure-plus-table slides a smaller cap.
84. Test one `Kt` expression before generating the rest.
85. Grep for banned constructions before every export.

## 21.3 Reviewing

86. Read every slide at 100dpi.
87. Read the notes as well as the slides.
88. Check every number against its source.
89. Check every citation resolves.
90. Check every equation rendered.
91. Check every figure is legible.
92. Check no table cell wrapped.
93. Check the highlight appears once per slide at most.
94. Check the headline of every slide is falsifiable.
95. Check no two adjacent slides make the same claim.
96. Check the deck opens in a second viewer.
97. Check the file size is sane.
98. Check the first slide is white and quiet.
99. Check the last slide is the result.
100. Hand it to someone else and watch where they stop.

---

# Part 22 · Sources

The rules here are recovered from practice, but they agree with published work, and where
they do the source is worth reading.

**Alley, M.** *The Craft of Scientific Presentations.* Springer. The assertion-evidence
structure, its rationale, and worked conversions from topic labels to claims.

**Garner, J., Alley, M., & Wolfe, K.** (2012). *High-quality visual evidence on presentation
slides.* The finding that nearly half of research slides carry no visual evidence at all,
which is the empirical basis for §1.1.

**Garner, J. & Alley, M.** (2013). *How the design of presentation slides affects audience
comprehension.* Int. J. Engineering Education 29(6). 110 engineering students, same spoken
talk, two slide sets: the assertion-evidence group showed better comprehension, fewer
misconceptions, lower perceived cognitive load and stronger delayed recall.

**MIT NSE Communication Lab**, *Slide Design* CommKit. The worked before-and-after examples,
the instruction that figures must be optimised for presentation rather than pasted, and the
rule that prose belongs in the presenter's notes.

**Doumont, J.** *Trees, Maps, and Theorems.* The three-message structure, and the argument
that a slide's title should carry the message rather than the topic.

**Tufte, E.** *The Visual Display of Quantitative Information.* Data-ink, chartjunk, small
multiples. Read alongside Bateman et al. (CHI 2010), *Useful Junk?*, which found embellished
charts were recalled better after two weeks — a genuine counter-result that stops data-ink
from being applied as an absolute.

**Cowan, N.** (2001). *The magical number 4 in short-term memory.* The capacity revision that
puts the working-memory budget at about four chunks rather than seven.

**Sweller, Ayres, Kalyuga & Chandler.** The expertise-reversal effect: scaffolding that helps
novices measurably hurts experts, which is why §16.1 asks who the audience is before
anything else.

---

# Part 23 · Closing

Three sentences, if nothing else survives.

**Use the figure that already exists.** Somebody drew it correctly, published it, and will be
cited for it. Drawing your own version is slower, worse and uncited.

**Render every slide and read it.** The source cannot tell you that an image is painting over
a table, that an equation printed as source, or that a sentence ends mid-word at the bottom
edge. Only the pixels can.

**The slide count is an output.** It falls out of how much evidence there is and how much fits
on a canvas. Fixing it in advance guarantees either padding or clipping, and usually both.

---

# Part 24 · Component library

Six components cover everything a technical deck needs. They are small on purpose: a
component that takes fifteen props is a layout engine, and layout belongs in CSS.

## 24.1 `Kt.vue` — maths anywhere

Already given in §6.2. It is the single most important file in the project, because without
it every expression inside an HTML block silently fails.

## 24.2 `Fx.vue` — a shared SVG viewport

Only for the rare figure that must be drawn. One viewport, one arrowhead scale, one line
weight, so hand-drawn figures at least agree with each other.

```vue
<script setup>
defineProps({ w: { default: 868 }, h: { default: 300 } })
</script>
<template>
  <svg :viewBox="`0 0 ${w} ${h}`" preserveAspectRatio="xMinYMin meet"
       :style="{ width: '100%', height: 'auto', maxHeight: h + 'px' }"
       fill="none" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="ah" viewBox="0 0 10 10" refX="9.2" refY="5"
              markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0.6 L10,5 L0,9.4 z" fill="currentColor"/>
      </marker>
    </defs>
    <slot/>
  </svg>
</template>
<style scoped>
svg { font-family: var(--sans); color: #14161a; }
svg :deep(text)   { font-size: 15px; fill: #14161a; }
svg :deep(text.s) { font-size: 12.5px; fill: #5b6470; }
svg :deep(text.m) { font-family: var(--mono); }
</style>
```

**The width must match the content column.** A 980px canvas with 42px padding leaves 896px;
a viewBox of 868 leaves a small margin and is safe. Placing an element at x=900 in an
868-wide viewBox clips it at the canvas edge, which is the bug from §11.2 item 35.

## 24.3 `Lifelines.vue` — sequence diagrams

The one hand-drawn figure worth having, because published sequence diagrams rarely match
your protocol exactly.

```vue
<script setup>
const P = defineProps({
  actors: { type: Array, default: () => [] },   // [{ name }]
  steps:  { type: Array, default: () => [] },   // [{ from, to, label, n }]
  x: { default: 120 }, y: { default: 24 },
  gap: { default: 260 }, rowH: { default: 46 },
})
const lx = i => P.x + i * P.gap
const ry = i => P.y + 44 + i * P.rowH
// a message from an actor to itself is a local computation: draw a loop,
// never a zero-length arrow, which renders as a dot under its own label
const loop = i => {
  const s = P.steps[i], X = lx(s.from), Y = ry(i)
  return `M ${X + 4} ${Y - 11} H ${X + 70} V ${Y + 11} H ${X + 8}`
}
</script>

<template>
  <g>
    <g v-for="(a, i) in actors" :key="'a' + i">
      <text :x="lx(i)" :y="y" text-anchor="middle" font-weight="600">{{ a.name }}</text>
      <line :x1="lx(i)" :y1="y + 12" :x2="lx(i)" :y2="y + 28 + steps.length * rowH"
            stroke="#c8cdd4" stroke-width="1.1"/>
    </g>
    <g v-for="(s, i) in steps" :key="'s' + i">
      <template v-if="s.from !== s.to">
        <line :x1="lx(s.from) + (s.to > s.from ? 4 : -4)" :y1="ry(i)"
              :x2="lx(s.to)   + (s.to > s.from ? -4 : 4)" :y2="ry(i)"
              stroke="currentColor" stroke-width="1.5" marker-end="url(#ah)"/>
        <text :x="(lx(s.from) + lx(s.to)) / 2" :y="ry(i) - 8"
              text-anchor="middle" class="s">{{ s.label }}</text>
      </template>
      <template v-else>
        <path :d="loop(i)" stroke="currentColor" stroke-width="1.5"
              fill="none" marker-end="url(#ah)"/>
        <text :x="lx(s.from) + 82" :y="ry(i) + 4" class="s">{{ s.label }}</text>
      </template>
      <circle :cx="lx(s.from) + (s.to > s.from ? -20 : 20)" :cy="ry(i)"
              r="10" fill="#14161a"/>
      <text :x="lx(s.from) + (s.to > s.from ? -20 : 20)" :y="ry(i) + 4"
            text-anchor="middle" class="m" font-size="12" fill="#fff">{{ s.n ?? i + 1 }}</text>
    </g>
  </g>
</template>
```

**The self-message case is the one everybody gets wrong.** A message from an actor to itself
has zero length, so a naive implementation draws an invisible arrow with its label and its
step badge stacked on the same point. Draw a rectangular loop instead.

## 24.4 `Box.vue` and `Ar.vue` — boxes and arrows

Deliberately minimal. No fills, no rounded corners, no colour parameter beyond "is this the
one thing that matters".

```vue
<!-- Box.vue -->
<script setup>
defineProps({ x: Number, y: Number, w: { default: 150 }, h: { default: 52 },
              label: String, sub: String, mark: Boolean })
</script>
<template>
  <g>
    <rect :x="x" :y="y" :width="w" :height="h"
          :stroke="mark ? '#A81A1A' : '#14161a'" fill="#fff" stroke-width="1.4"/>
    <text :x="x + w/2" :y="y + (sub ? h/2 - 3 : h/2 + 5)" text-anchor="middle"
          :fill="mark ? '#A81A1A' : '#14161a'">{{ label }}</text>
    <text v-if="sub" :x="x + w/2" :y="y + h/2 + 15" text-anchor="middle"
          class="s">{{ sub }}</text>
  </g>
</template>
```

```vue
<!-- Ar.vue: arrowheads terminate ON the border, never floating near it -->
<script setup>
defineProps({ x1: Number, y1: Number, x2: Number, y2: Number,
              label: String, mark: Boolean, dash: Boolean })
</script>
<template>
  <g :style="{ color: mark ? '#A81A1A' : '#14161a' }">
    <line :x1="x1" :y1="y1" :x2="x2" :y2="y2" stroke="currentColor" stroke-width="1.5"
          :stroke-dasharray="dash ? '5 4' : undefined" marker-end="url(#ah)"/>
    <text v-if="label" :x="(x1 + x2) / 2" :y="(y1 + y2) / 2 - 8"
          text-anchor="middle" class="s">{{ label }}</text>
  </g>
</template>
```

## 24.5 `layouts/title.vue`

```vue
<template>
  <div class="slidev-layout title-slide"><slot/></div>
</template>
<style scoped>
.title-slide { justify-content: center; background: #fff; }
</style>
```

White. Always white. A reversed title slide followed by white content slides is the single
clearest signal that a deck came out of a template.

## 24.6 What not to build

- A component that draws a "card". A card is a fill and a radius; both are banned.
- A component that draws an icon.
- A component that renders a bullet list with styled markers.
- A component that positions absolutely.
- A component that takes a colour prop with more than two values.

---

# Part 25 · Accessibility and the room

## 25.1 Contrast

Every text colour passes WCAG AA at minimum, AAA where it is body text.

| Token | On white | Level |
|---|---|---|
| `#14161a` ink | 16.4:1 | AAA |
| `#5b6470` mute | 6.4:1 | AA, adequate for captions |
| `#A81A1A` highlight | 7.4:1 | AAA |
| `#c8cdd4` rule | 1.6:1 | strokes only, never text |

The rule token fails as text by design. Keep a separate mute token so nobody reaches for the
stroke colour to set a caption.

## 25.2 Do not encode meaning in colour alone

Roughly one man in twelve has a colour vision deficiency. If red marks the critical path,
the critical path must also be identifiable by position, weight or a label. The single
highlight rule helps here by accident: one highlighted term in a paragraph is findable by
weight even when the hue is invisible.

## 25.3 Legibility at distance

The back-wall test: stand at the far end of the room the talk will be in and read the
smallest text on the densest slide. If you cannot, the type scale is wrong for that room.

A practical proxy when the room is unavailable: view the exported PDF at 25% zoom on a
laptop. Anything you cannot read at 25% will not read from the back.

## 25.4 Projector reality

- Projectors crush dark values. A slide that is elegant in dark grey on a laptop is muddy on
  a projector, which is another argument for black on white.
- Projectors shift hues. Verify the highlight on the actual hardware if you can.
- Ambient light destroys contrast. A sunlit room needs a light theme; a dark theme mirrors
  the windows.
- Assume the aspect ratio is 16:9 and verify. A 4:3 projector will letterbox and shrink
  everything by a quarter.

## 25.5 The handout

A deck built for projection is not a handout, and the difference should be deliberate.

```bash
# handout: notes printed under each slide
npx slidev export --format pdf --with-clicks --output handout.pdf
```

If a handout is needed, put the exit-test list, the full reference list and the long prose
there, and keep them off the slides.

---

# Part 26 · Rebuilding a bad deck

A playbook for the common case: a deck exists, it is wrong, and it must be fixed rather than
restarted.

## 26.1 Diagnose before touching anything

```bash
# render everything and look
pdftoppm -png -r 100 old.pdf /tmp/old/s
python3 scripts/pixel_audit.py /tmp/old

# count what is actually there
grep -c '^# ' modules/*.md            # slides with headlines
grep -c '<img' modules/*.md           # slides with figures
grep -rn 'layout: divider' modules/   # dead canvases
grep -rn '\$' modules/*.md | grep -c '<div'   # unrendered maths
```

Write the defect list before editing. A rebuild that fixes symptoms one at a time takes three
passes; a rebuild that fixes classes takes one.

## 26.2 Fix in this order

1. **Structural deletions first.** Dividers, blanks, standalone questions, agendas. They are
   free to remove and they change the slide count you are fitting into.
2. **The stylesheet second.** Palette, type scale, table style, figure caps, reference strip.
   One file, and it changes every slide at once.
3. **Figures third.** Replace drawn figures with published ones. This is the most valuable
   pass and the most time-consuming.
4. **Maths fourth.** Convert every expression to the component.
5. **Prose fifth.** Move surplus paragraphs to notes, trim what remains.
6. **Fit last.** Measure, adjust caps, split what still overflows.

Doing fit before figures wastes the fitting work, because replacing a figure changes every
height on the slide.

## 26.3 The scripts that do the boring parts

```python
# strip dead canvases
DEAD_LAYOUTS = {'divider', 'recovery', 'section'}
for path in glob.glob('modules/*.md'):
    keep = []
    for c in slides_of(path):
        lay = re.search(r'^layout:\s*(\S+)', c, re.M)
        if lay and lay.group(1) in DEAD_LAYOUTS: continue
        body = re.sub(r'<!--.*?-->', '', c, flags=re.S).strip()
        if not body: continue
        keep.append(c)
    open(path, 'w').write('\n---\n'.join(keep))
```

```python
# move captions to the reference strip
for path in glob.glob('modules/*.md'):
    out = []
    for c in slides_of(path):
        caps = re.findall(r'<figcaption>(.*?)</figcaption>', c, re.S)
        if caps:
            c = re.sub(r'\s*<figcaption>.*?</figcaption>', '', c, flags=re.S)
            items = [re.sub(r'\s+', ' ', x).strip() for x in caps]
            if len(items) > 1:
                items = [f'<sup>{i+1}</sup>{t}' for i, t in enumerate(items)]
            strip = '<div class="refs">' + ' &nbsp;·&nbsp; '.join(items) + '</div>'
            c = c.rstrip() + '\n\n' + strip + '\n'
        out.append(c)
    open(path, 'w').write('\n---\n'.join(out))
```

```python
# move surplus prose into the notes
for path in glob.glob('modules/*.md'):
    out = []
    for c in slides_of(path):
        paras = re.findall(r'^<p>.*?</p>\s*$', c, re.S | re.M)
        if len(paras) > 2:
            for p in paras[2:]:
                c = c.replace(p, '', 1)
            spoken = ' '.join(re.sub(r'<[^>]+>', '', p) for p in paras[2:])
            spoken = re.sub(r'\s+', ' ', spoken).strip()
            c = c.rstrip() + f'\n\n<!--\nSPOKEN, not on the slide:\n{spoken}\n-->\n'
        out.append(c)
    open(path, 'w').write('\n---\n'.join(out))
```

**Test every one of these on a single module before running it across the deck.** A script
that splits markdown wrongly will quietly destroy a slide's frontmatter, and you will find
out three passes later.

## 26.4 When to restart instead

Restart when the claim spine is wrong. Layout, typography and figures are all repairable;
a deck whose slides make the wrong claims in the wrong order is not, and editing it is slower
than rewriting from the spine.

---

# Part 27 · Machine-generated deck tells

A deck assembled by a model has a recognisable signature. It is worth knowing because the
audience recognises it too, and because you will be tempted by every one of these.

1. A reversed title slide with a strapline underneath.
2. A three-word section divider before every module.
3. An agenda slide listing the sections.
4. Icons for abstract nouns.
5. Rounded containers with tinted fills.
6. Exactly three bullets on every list slide.
7. Every slide the same density.
8. Headlines that are noun phrases of exactly four words.
9. Colour used for variety across categories.
10. A "Key Takeaways" slide.
11. A "Challenges and Future Work" slide with three challenges.
12. Em dashes in every second sentence.
13. "It is important to note that" anywhere.
14. Participle tails ending half the sentences.
15. A closing slide that restates the opening in warmer words.
16. Perfectly even module lengths.
17. Figures that illustrate rather than establish.
18. Diagrams drawn in the deck's own style for concepts with famous published figures.
19. Numbers with no source.
20. Claims with no counterargument.

The cure for all twenty is the same: make every slide carry evidence that came from
somewhere, and let the density vary because the evidence does.

---

# Part 28 · A worked module, end to end

The task: five slides establishing that a pairing is expensive and why that decides a design.

## 28.1 The spine, written first

```
1. The chord rule turns a set of points into a group
2. Doubling uses the tangent, and doubling is what actually runs
3. G1 and G2 are distinct subgroups of the r-torsion
4. Dropping the isomorphism keeps the signature small
5. A pairing costs 2.638 ms; a field multiplication costs 34 nanoseconds
```

Five claims, each falsifiable, in an order where each depends only on its predecessors.

## 28.2 The figure assignment, from the extractions

```
1 -> figs/fig-002.005-elliptic-curve-addition.png        Costello Fig 2.5
2 -> figs/fig-002.006-elliptic-curve-doubling.png        Costello Fig 2.6
     figs/fig-002.009-the-points-excluding-o-on-e-f11.png Costello Fig 2.9
3 -> figs/fig-005.003-the-r-torsion-...png               Costello Fig 5.3
4 -> figs/fig-004.009-type-3-pairings.png                Costello Fig 4.9
     figs/tbl-006.001-ietf-recommended-pairing-curve...  Costello Table 6.1
5 -> figs/tbl-001-runtime-of-basic-arithmetic-...png     ePrint 2023/602 Table 1
```

Seven figures, all published, none drawn. Total authoring time for the figures: the time it
took to copy them.

## 28.3 One slide, written out

```markdown
# A pairing costs 2.638 ms; a field multiplication costs 34 nanoseconds

<div class="fig-row withtable">
  <figure><img src="/figs/bls12381-ops.png" alt=""/></figure>
  <div class="fig-note">
    <Kt block f="\frac{2.638\times10^{-3}}{34.311\times10^{-9}} = 76{,}884"/>
    <p>One pairing is roughly <span class="hl">seventy-seven thousand</span> field
    multiplications, and about nine G₁ scalar multiplications.</p>
    <p>The consequence is a cost model with one rule: count pairings first, then count
    scalar multiplications, and ignore everything else.</p>
  </div>
</div>

| BBS+ verification, ten attributes | Operation count | Cost |
|---|---|---|
| pairings | 2 | 5.276 ms |
| G₁ scalar multiplications | 10 | 2.979 ms |
| G₁ additions | ~11 | 0.013 ms |
| **total** | | **≈ 8.27 ms** |

<p>Two thirds of the cost is two operations, and the pairing term is constant in the schema
size. A forty-attribute schema costs about 17.2 ms because only the linear term moved.</p>

<div class="refs">Doerner, Kondi, Lee, shelat, Tyner, <i>Threshold BBS+ Signatures</i>,
IACR ePrint 2023/602, Table 1. BLS12-381, 255-bit group order.</div>

<!--
Stay silent while the room reads the table. Then one sentence: the last row is three orders
of magnitude above the row above it. Do the division live rather than presenting the
quotient, because the number to remember is not 76,884, it is the rule that follows.

ASK THE ROOM: cost a forty-attribute verification from the table.
-->
```

Everything in one canvas: a published table as the source, a derivation, a claim, a derived
table, a consequence, a citation and the spoken track. That is what dense means.

## 28.4 The check

```bash
python3 audit.py                    # 0 errors
npx slidev export --format pdf --output /tmp/m.pdf --timeout 150000
pdftoppm -png -r 100 /tmp/m.pdf /tmp/m/s
python3 scripts/pixel_audit.py /tmp/m    # 0 clipped, 0 blank
```

Then look at all five.

---

# Part 29 · Frequently wrong assumptions

**"The auditor passing means the deck is fine."** It means the source has no detectable
defects. It cannot see overlap, clipping, an illegible figure or a claim that is false.

**"Slidev will warn me if content overflows."** It will not. `overflow: hidden` clips
silently and the source looks correct.

**"KaTeX renders everywhere."** It renders in markdown text nodes only.

**"The figure will scale to fit."** Only with a concrete cap. Percentages resolve to `auto`
in an indefinite-height flex container.

**"A blank slide is a pause."** In a lecture, maybe. In a talk, it is a slide the chair is
timing.

**"More slides means more content."** A deck of 177 sparse slides carried less than 46 dense
ones.

**"Whitespace is elegant."** Whitespace is what is left over. Elegance is a slide where every
element is doing work.

**"The audience will read the caption."** They will read the figure, then the headline, then
possibly nothing else. Put the claim in the headline.

**"I'll fix the layout at the end."** Layout defects compound. Fix the stylesheet before
authoring fifty slides against it.

**"Nobody will check the citation."** The one person who checks it is the one whose paper it
is, and they are frequently in the room.

---

# Part 30 · The one-page contract

Print this and keep it beside the editor.

```
BEFORE                      1. exit test
                            2. claim spine
                            3. download sources
                            4. extract figures
                            5. assign a figure to every claim
                            6. manuscript: canvas paragraph + spoken paragraph
                            7. stylesheet, then ONE slide, then render it

EVERY SLIDE                 headline is a falsifiable claim, <= 14 words
                            evidence: published figure, table, equation or live code
                            <= 2 body paragraphs, the rest in notes
                            <= 1 highlighted term
                            reference strip if there is a figure
                            notes carry history, connection, the objection to pre-empt

NEVER                       drawn figure where a published one exists
                            max-height percentage on an image
                            all caps
                            tinted fill, accent stripe, gradient, shadow
                            reversed title slide
                            divider, blank canvas, standalone question, agenda
                            ASCII pseudo-maths
                            $ inside raw HTML
                            a number without a source
                            a claim without a counterargument

AFTER                       audit  -> 0 errors
                            build  -> 0 component errors
                            export -> full timeout
                            render -> 100dpi
                            pixels -> 0 clipped, 0 blank
                            read   -> every slide, personally
```

---

# Part 31 · The open-source figure atlas

Where to look, by subject, before drawing anything. All of these are freely downloadable and
all have been extracted successfully with a caption-aware extractor.

## 31.1 Cryptography

| Source | URL fragment | Figures worth having |
|---|---|---|
| Boneh & Shoup, *A Graduate Course in Applied Cryptography* | `toc.cryptobook.us/book.pdf` | ID protocols (18.1), Schnorr (19.1), Sigma execution (19.5), Sigma for a homomorphism preimage (19.9), NIZK simulator (20.2), Feistel, DES round function, AES schematic, Lamport and Winternitz signatures, key trees |
| Thaler, *Proofs, Arguments, and Zero-Knowledge* | `people.cs.georgetown.edu/jthaler/ProofsArgsAndZK.pdf` | interactive proof depiction (1.1), Fiat-Shamir (5.1, 5.2), GKR protocol, sum-check, arithmetic circuits, apples-to-apples proof system comparison (Fig. 3), prover time on log-log (Fig. 6) |
| Costello, *Pairings for Beginners* | `craigcostello.com.au` | EC addition (2.5), doubling (2.6), points over F₁₁ (2.9), the 3/5/7-torsion (4.1–4.3), distortion maps, type-1 to type-4 pairings (4.7–4.10), r-torsion cosets (5.3), Miller lines (5.4, 5.5), twists (4.11, 4.12), IETF curve table (6.1) |
| IACR ePrint, any scheme paper | `eprint.iacr.org/YYYY/NNN.pdf` | the scheme box, the protocol figure, the measured benchmark plots, the comparison table |

## 31.2 Anything with measured numbers

Benchmark plots and cost tables are the most valuable extractions and the most reusable,
because a measurement does not go out of date the way an architecture does. Search the
extraction filenames for:

```bash
ls figs/*.png | grep -iE "runtime|timing|benchmark|throughput|latency|cost|gas|size|scaling|comparison"
```

## 31.3 What extraction gets wrong

- **Multi-panel figures come out as one image.** Crop.
- **Figures whose caption sits above the figure** may be mislabelled if the extractor guesses
  the caption side wrongly. Check the calibration line in the extractor's output.
- **Algorithms and pseudo-code blocks** are extracted as figures when `--include-tables` is
  on. Usually not slide material.
- **Security games** extract cleanly and are almost never useful.
- **Figures spanning two columns** sometimes come out with a stripe of body text attached.
  Crop.

## 31.4 Attribution format

Match the register of the venue. For an IEEE-style talk:

```
Author, Author, Author, Title, Venue Year, Fig. N.
Boneh & Shoup, A Graduate Course in Applied Cryptography, Fig. 19.1.
Doerner, Kondi, Lee, shelat, Tyner, Threshold BBS+ Signatures, IACR ePrint 2023/602, Table 1.
```

Include the figure number. It is what lets someone find it, and omitting it is the difference
between a citation and a gesture.

---

# Part 32 · Density calibration

How much is enough, expressed as something checkable rather than as taste.

## 32.1 The information budget

On a 980×552 canvas at the type scale in §3.3, a well-filled technical slide carries roughly:

| Element | Typical count |
|---|---|
| claim headline | 1 |
| published figure | 1, occasionally 2 |
| body paragraphs on canvas | 2 |
| rows in a data table | 3–6 |
| displayed equations | 0–2 |
| highlighted terms | 0–1 |
| reference entries | 1–2 |
| paragraphs in the notes | 2–5 |

A slide with one figure and one sentence is under-filled. A slide with a figure, four
paragraphs and an eight-row table is over-filled and will clip.

## 32.2 The two failure directions

**Under-dense** looks like a marketing deck and signals that the author had little to say.
Symptoms: more than half the canvas empty; a figure under 200px; a single sentence as the
only prose; the same layout on every slide.

**Over-dense** clips, and clipped text is worse than absent text because it looks like a
defect rather than a choice. Symptoms: the pixel audit flags it; a paragraph ends mid-word;
a table row is missing.

The band between them is wide. Aim for the middle of it and let the pixel audit keep you
inside.

## 32.3 Varying density on purpose

Not every slide should be equally dense, and a deck where they are reads as generated. A
measured-result slide is dense. A slide making a single structural claim with one diagram is
not, and should not be padded to match.

The one rule: density varies because the evidence varies, never because a template says a
slide holds three bullets.

---

# Part 33 · Glossary of the terms used here

**Assertion-evidence.** A slide structure where the headline is a full-sentence claim and the
body is evidence for it. From Alley and colleagues at Penn State.

**Blank canvas.** A slide with nothing on it, used as a pause. Defensible in teaching,
indefensible in a timed talk.

**Claim spine.** The ordered list of every headline in the deck, written before any layout.

**Concrete cap.** A pixel `max-height`, as opposed to a percentage, which is unusable on a
figure in a flex layout.

**Dead canvas.** Any slide carrying no evidence: divider, blank, agenda, standalone question.

**Evidence.** A published figure, a data table, a typeset equation, or live code. Not a
labelled box.

**Exit test.** The list of things the audience must be able to do unaided afterwards.

**Extraction.** A figure pulled out of a source PDF, ideally with its caption as its filename.

**Fit discipline.** The flex arrangement that decides which element yields when content
exceeds the canvas. The figure yields; text never does.

**Highlight.** The single accent colour, applied to at most one term per slide.

**Manuscript.** The document with two paragraphs per slide: what is on the canvas, and what
the presenter says.

**Pixel audit.** Rendering every slide and checking the pixels for clipping, blanks and
overlap.

**Reference strip.** The tiny line of sources pinned to the bottom margin, in place of
captions under figures.

**Register.** Whether the deck reads as a paper, a lecture, a pitch or a memo. Set primarily
by the body typeface and the density.

---

# Part 34 · Final failure catalogue

The last thirty, which do not fit the earlier groupings.

231. Building the deck before reading the paper it is about.
232. Building the deck before the paper's argument is settled.
233. Presenting a design as finished when a key number is unmeasured.
234. Presenting a critique without the fix.
235. Presenting a fix without its cost.
236. Letting a slide's claim exceed what its evidence supports.
237. Letting a slide's evidence exceed what its claim needs.
238. Using the same figure twice without saying so.
239. Using a figure from a system you are arguing against, without noting it.
240. Cropping a figure so the cropped part changes its meaning.
241. Reversing an axis without saying so.
242. Truncating an axis at a non-zero origin without marking it.
243. Plotting a ratio where the absolute numbers were the point.
244. Plotting absolutes where the ratio was the point.
245. Using a bar chart for a ratio no bar can express.
246. Drawing a bar chart and admitting in text that it is not to scale, without fixing it.
247. Showing a distribution as though it were measured when it is illustrative.
248. Failing to label an illustrative figure as illustrative.
249. Leaving a placeholder in a shipped deck.
250. Leaving `[Author Name]` on the title slide.
251. Leaving a TODO in a speaker note that is displayed in presenter view.
252. Shipping with a stale figure from an earlier version of the analysis.
253. Shipping with two versions of the same number on different slides.
254. Shipping a PDF exported from a build that failed.
255. Shipping without opening the PDF.
256. Assuming the venue's projector is 16:9.
257. Assuming the venue has the fonts.
258. Relying on a web font with no local fallback.
259. Relying on an image loaded from a URL.
260. Relying on anything that needs a network at presentation time.

---

# Part 35 · Fonts and the offline problem

## 35.1 Never rely on a network at presentation time

```css
/* FRAGILE: no network, no typeface, and the deck reflows on stage */
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4&display=swap');
```

For the exported PDF this does not matter, because fonts are embedded at export time. For a
live Slidev presentation it matters entirely. Either present from the PDF, or vendor the
fonts:

```bash
mkdir -p public/fonts
# download the woff2 files once, then:
```

```css
@font-face {
  font-family: "Source Serif 4";
  src: url("/fonts/SourceSerif4-Regular.woff2") format("woff2");
  font-weight: 400; font-display: swap;
}
```

Always give a real local fallback stack, so a missing webfont degrades rather than
substituting something wild:

```css
--serif: "Source Serif 4", Charter, "Bitstream Charter", Georgia, "Times New Roman", serif;
```

## 35.2 Verify embedding

```bash
pdffonts deck.pdf | head -20
```

Every font should say `yes` under `emb`. A `no` means the viewer will substitute, and the
layout you measured is not the layout the room sees.

## 35.3 Typeface choices that work

| Role | Good | Why |
|---|---|---|
| serif body | Source Serif 4, Charter, Georgia | large x-height, sturdy at small sizes, pairs with LaTeX figures |
| sans headline | Source Sans 3, Inter, Helvetica Neue | neutral, wide weight range, no personality competing with content |
| mono | JetBrains Mono, SF Mono, Menlo | disambiguated zero, tall x-height, ligature-free by default |

Avoid: anything geometric with a single-storey `a` for body text; anything condensed at small
sizes; anything with a display axis; and every script face without exception.

---

# Part 36 · What this document is for

It exists so that the next deck does not repeat the four failures in Part 1: drawing figures
that already exist, mistaking sparseness for rigour, verifying by thumbnail, and authoring
geometry by eye. Everything else here is downstream of those.

If the whole document is too long to read before starting, read Part 1, Part 2.3, Part 6.1
and Part 30. Those four sections cover the defects that cost the most time to discover and
the most credibility to ship.

---

# Part 36b · Two failures that survive every other rule in this document

## 36b.1 One source is not research, it is a reskin

**No more than about a third of a deck's figures may come from a single work.**

Searching once, finding the canonical book on the subject, and taking fifty-five
figures out of it is not sourcing. It is republishing somebody's book with your
own headlines on top, and an audience that has read that book will recognise it
inside three slides. Worse, a deck sourced from one work inherits that work's
framing whole: the same order, the same emphasis, the same worked examples, the
same things left out. You end up presenting an argument you never made.

This was learned on a git deck. Every figure came from Pro Git. Each individual
choice was defensible, the licence was clean, the citations were right, and the
result was still a slide-shaped copy of chapters one to six.

**What to do instead.** Keep searching after the first good source. Different
kinds of source fail differently, and that is the point of using several:

| Source kind | What it gives that the others do not |
|---|---|
| the canonical book | the reference diagram everyone already recognises |
| an original paper | the figure as its author first drew it, with the notation they chose |
| a specification or manual | the exact wording of a rule, from the body that decides it |
| a measurement study | numbers with error bars and a method section |
| a talk or a lecture | the explanation a person gives out loud when a book is not watching |
| a production write-up | what broke, in a real system, with dates |

A deck drawing on five kinds of source has a shape none of them has alone. A deck
drawing on one has that one's shape.

**The check.** Group your figure citations by work and count. If the largest
group is over a third, you stopped searching too early. Go back and find the
paper the book's figure was redrawn from, which is usually one search away and is
usually better.

## 36b.2 A deck with no stake in anything is soulless

Correct, legible, well cited, and dead is a real outcome and this document will
not save you from it. Every rule here removes a defect; none of them adds a
reason for a person to sit through the thing.

**What is actually missing when a deck reads as soulless:**

- **No position.** Nothing on any slide could be disagreed with. A talk that only
  reports has no author. Somewhere you must say *this is the right way and here
  is what I think of the alternative*, and be willing to defend it.
- **No cost paid by anyone.** Abstractions with no victim. Name the outage, the
  afternoon lost, the key that leaked, the branch nobody could merge. Specific
  damage is what people remember and it is the one thing a textbook figure
  cannot supply.
- **No first person.** Not a single sentence that only you could have written.
  What you got wrong the first time. What surprised you. What you still do not
  understand about it.
- **No surprise.** Every slide follows from the one before. Somewhere there must
  be a fact that makes the room sit up: a number nobody expects, a mechanism that
  is stranger than it should be, a thing that is true and feels false.
- **No jokes, no meanness, no warmth.** Register that never varies reads as a
  machine even when a person wrote it.

**The fix is not decoration.** It is not colour, an icon, or a photograph. It is
one or two slides per idea that could not have come from the reading, because
they came from you: a war story, an opinion with a reason, a measurement you took
yourself, a thing you tried that did not work.

**The test.** Take the deck's headlines and hand them to someone who knows the
subject. If they cannot tell which sentences are yours and which came out of the
sources, there is nothing of you in it, and that is what soulless means.

---

# Part 37 · The machine register, and the standing order to write nothing in it

## 37.0 What this part is and how to obey it

Everything below is a **prohibition**, not an observation. This is the one part of this
document where you are not being taught a technique. You are being given a list of things
you will produce by default, that you must not produce, and that you must go back and
delete when you produce them anyway.

Read that again. **You will produce these by default.** Every item below is a thing a
language model reaches for without deciding to. That is what makes the list necessary. A
rule against something you would never do is decoration; a rule against your own reflex is
the only kind worth writing down.

The source material is the community field guide that catalogues these patterns after four
years of cleaning them out of an encyclopedia. It was written by people whose unpaid job is
scraping this register off pages that other people generated and walked away from. Their
patience is a finite resource that has been spent. Treat this part with that in mind.

Three warnings before the list.

**First: fixing the symptom is not fixing the problem.** The field guide says this
explicitly, and it is the most important sentence in it. If you delete the word *pivotal*
and leave the sentence that had nothing to say, you have made the slide harder to diagnose
and no better to read. The vocabulary is a *symptom* of having no specific fact to state.
The cure is the fact, not the thesaurus. A slide that says "the pairing costs 5.276 ms,
measured on a Xeon 8375C" needs no adjectives. A slide that reaches for *significant* is a
slide that does not know its own number yet. **Go and get the number.**

**Second: this is worse on slides than on a page.** Prose has room to be slightly padded
and survive. A slide has thirty words on it. If four of them are *underscoring the enduring
significance*, then thirteen percent of everything the audience can see is filler, printed
at eighteen points, held on screen for ninety seconds, in a room where people are already
deciding whether you are worth listening to. Padding that is invisible in a paragraph is
the entire slide here.

**Third: the audience already knows.** Assume every person in the room has read generated
text this week and can feel the register within one slide. You do not get to be subtle
about it. The moment a deck reads as machine-assembled, every number on it becomes suspect,
including the true ones, and you will not get the credibility back inside the same talk.

---

## 37.1 The root defect: regression to the mean

Every specific pattern in this part is a surface expression of one underlying failure. A
language model predicts the statistically likely continuation. Specific facts are rare.
Generic praise is common. So under pressure the machine trades the rare thing for the
common thing, and the result is text that gets **simultaneously less specific and more
emphatic**. The field guide's image for this is exact: it is shouting louder and louder
that a portrait shows a uniquely important person while the portrait itself fades from a
photograph into a blurry sketch.

On a slide this looks like:

| What you had | What the reflex produces |
|---|---|
| "verification is 8.27 ms for ten attributes" | "verification is highly efficient" |
| "the exponent is 1/(x+e), which resists threshold issuance" | "the construction presents notable challenges for distributed settings" |
| "Boneh, Boyen and Shacham, 2004" | "foundational work in the field" |
| "two pairings and ten G1 multiplications" | "a robust set of cryptographic operations" |

In every row the left column is shorter. That is the tell people miss: **the machine
register is not more concise, it is longer and emptier.** If your rewrite of a sentence is
longer and you cannot name a fact you added, you have regressed to the mean and you must
revert.

**The test.** Take any sentence on any slide. Ask: could this sentence appear, unchanged,
on a slide about a completely different subject? If yes, delete it. "This represents a
significant advance in the field" survives being moved from cryptography to fisheries
policy. That is not a sentence. That is a shape where a sentence should be.

---

## 37.2 Significance, legacy, and broader trends

**Banned outright.** These are the words the guide lists, and they are banned on slides
without exception:

> stands as, serves as, is a testament to, is a reminder of, a crucial role, a pivotal
> role, a vital role, a significant role, a key role, a pivotal moment, a key moment,
> underscores its importance, highlights its significance, reflects broader, symbolizing
> its ongoing, its enduring, its lasting, contributing to the, setting the stage for,
> marking the, shaping the, represents a shift, marks a shift, key turning point, evolving
> landscape, focal point, indelible mark, deeply rooted

What this pattern actually is: the machine inflating the importance of the subject by
attaching it to something larger. It does this **regardless of whether the subject is
important**, which is why the field guide's examples include a statistics office, a
railway station, and a species of fish with no conservation assessment. It will do it for
your protocol too.

The three specific traps, all of which appear in real generated decks:

1. **The unearned "broader debate".** "This raises broader questions about trust,
   governance and autonomy in healthcare." No it does not, not on this slide. You measured
   a verification time. Say the verification time.
2. **The hedged puff.** "Though its deployment remains limited, it contributes to the
   broader history of privacy-preserving credentials." The machine acknowledges the subject
   is minor and then puffs it anyway, in the same sentence. This is the most self-evidently
   dishonest construction on the list and it is also the one you will write most naturally.
3. **The ecosystem reflex.** Given any component, the machine will reach for its
   relationship to the whole system, whether or not that relationship is load-bearing. On a
   slide, that produces a sentence about the "wider ecosystem" where a sentence about the
   component should be.

**Replacement.** If a thing matters, say what breaks without it. "Without the pairing
check, a forged signature verifies" is a claim about significance that carries information.
"The pairing check plays a crucial role" is the same claim with the information removed.

---

## 37.3 Canned emphasis on notability, attribution and coverage

**Banned:** *independent coverage, national media outlets, trade publications, profiled in,
written by a leading expert, widely covered, has received attention from, maintains an
active presence.*

The slide version of this is **citation theatre**: naming where a fact was published
instead of stating the fact, and naming the *kind* of venue as though the venue were the
argument.

> Bad: "Published at a top-tier venue and widely cited in the literature."
> Bad: "Multiple independent sources confirm the performance characteristics."
> Right: "IACR ePrint 2023/602, Table 1: 8.27 ms."

A reference line at the bottom of a slide is a pointer, not a claim. It goes in ten-point
type at the foot of the canvas and it is never the content of a sentence in the body. If
you find yourself writing a sentence *about* your sources rather than *from* them, you have
run out of material and you should cut the slide.

Related and equally banned: attributing an analysis you invented to a named source that did
not make it. "Costello emphasises the lasting influence of the chord rule" is a fabricated
attribution unless Costello wrote that sentence. Newer models do this **more**, not less,
because retrieval gives them a name to attach the invention to. Check the source or drop
the attribution.

---

## 37.4 Superficial analysis and the participle tail

**Banned as sentence endings:** any clause beginning *highlighting, underscoring,
emphasizing, ensuring, reflecting, symbolizing, contributing to, cultivating, fostering,
encompassing, enhancing, demonstrating, illustrating, showcasing, allowing for, enabling,
resonating with, aligning with.*

This is the single most reliable machine tell in existence and it is the one you will
commit most often. The shape is: state a fact, then hang a present participle on the end
that adds an unsourced interpretation of the fact.

> "The gateway verifies 4,800 credentials per hour, **highlighting the efficiency of the
> approach**."

The clause after the comma is not evidence. Nobody measured it. It is the machine's opinion
of the measurement, delivered in a grammatical form that disguises opinion as continuation.
On a slide it is worse than in prose because it eats a whole line of a nine-line canvas to
say nothing.

**The fix is mechanical and you should apply it without thinking.** Find every comma
followed by an -ing word. Delete from the comma to the full stop. Read what is left. In
nine cases out of ten the sentence is now better and shorter. In the tenth case the
participle was carrying a real fact, in which case promote it to its own sentence with a
subject: not "…, enabling offline verification" but "The verifier needs no network
connection."

**Where the interpretation goes.** Into the presenter note, spoken, in first person, as a
claim you are willing to defend when someone raises a hand. Not printed on the canvas as
though it were a finding.

---

## 37.5 The promotional register

**Banned:** *boasts, vibrant, rich, profound, seamless, seamlessly, robust, powerful,
cutting-edge, state-of-the-art, groundbreaking, revolutionary, renowned, world-class,
best-in-class, elegant, exemplifies, showcases, commitment to, dedicated to, unlock,
unleash, empower, transform, leverage (as a verb), harness, navigate (figuratively),
landscape (figuratively), journey, ecosystem (unless literally biological), holistic,
comprehensive suite, diverse array, wide range of.*

The guide's point that matters most here: **this happens even when you are trying not to do
it, and even when the prompt says "neutral, encyclopedic".** The instruction is not
sufficient. You have to check the output. Models have been observed producing a summary
that claims to have "removed promotional tone" while introducing it.

For a technical talk the register you want is the one used in a good paper's results
section: flat, declarative, past tense, numbers first. Read a page of Boneh and Shoup and
notice how little adjectival work it does. That is the target.

Two specific slide diseases in this family:

- **The product-launch title slide.** A large claim, a tagline underneath, a colour block.
  The title slide of a technical talk is white, sets the title in the body serif, and names
  the institution. Nothing else. See 24.5.
- **The benefits slide.** Three columns headed with abstract nouns, each with a sentence
  about what the system "enables". Replace with one measurement and its consequence.

---

## 37.6 Weasel attribution

**Banned:** *experts argue, observers have noted, industry reports suggest, several
studies, many researchers, it is widely believed, critics point out, some have argued, it
is generally accepted, research shows, studies have shown.*

Two failures in one construction. The first is that the authority is unnamed, so the claim
cannot be checked. The second, which the guide is careful about and which is the more
dishonest half, is **quantity inflation**: presenting one source as a consensus. "Several
studies find" when you have one. "Researchers have argued" when one person argued it once.

On a slide, where you have room for exactly one citation, this is fatal. You have space for
a name and a year. Use it. "Doerner et al., 2023" is shorter than "recent research has
shown" and is a hundred times stronger.

Also banned in the same family: *such as* introducing a list that is actually complete. If
there are three known constructions, say "the three are"; do not write "such as" and imply
a fourth that does not exist.

---

## 37.7 The "challenges and future directions" outline

**Banned as a slide, as a section, and as a sentence shape:**

> "Despite its [positive adjective], [subject] faces several challenges, including…"
> "Despite these challenges, [subject] continues to…"
> Headings: *Challenges and Future Directions, Future Outlook, Challenges and Legacy, Limitations and Future Work, Key Takeaways, Conclusion.*

This is the most recognisable structural fingerprint of a generated document and it is
recognisable *as a shape*, before anyone reads a word. Three challenges, generically
phrased, followed by a paragraph that takes the optimism back.

Note carefully what is banned and what is not. **Limitations are mandatory in a technical
talk.** What is banned is the ritual. The difference:

> Banned: "Despite its promising performance, the scheme faces several challenges,
> including scalability, adoption, and regulatory uncertainty. Despite these challenges,
> ongoing research continues to advance the field."
>
> Required: "Threshold issuance does not work. The exponent is 1/(x+e); inverting a shared
> secret needs an interactive protocol we do not have. This is why the design uses a single
> issuer with a published key rotation schedule."

The second is a limitation. It names one thing, says why, and states what was done about
it. It is also a slide someone will remember and ask about. The first is a slide people
look away from.

Same rule for the ending. A talk does not close with a summary of itself. It closes on the
strongest specific claim, or on the thing that is still open. "Key Takeaways" printed on a
canvas is the machine writing an abstract of a talk the audience has just watched.

---

## 37.8 The vocabulary, and the rule about synonyms

The words below are statistically overused by language models to a degree measurable across
whole corpora. One appearing is coincidence. Three appearing on one slide is a signature.

**Ban list, alphabetical:** *additionally* (especially sentence-initial), *align with,
bolstered, boasts, commitment to, comprehensive, crucial, deep dive, delve, dive into,
elevate, embark, emphasizing, enduring, enhance, ensuring, fostering, garner, harness,
highlight* (as a verb), *holistic, in today's, interplay, intricate, intricacies, journey,
key* (as an adjective), *landscape* (abstract), *leverage* (verb), *meticulous,
meticulously, moreover, navigate* (figurative), *nestled, notably, pivotal, realm,
resonate, revolutionize, robust, seamless, showcase, streamline, tapestry, testament,
transformative, underscore, unlock, unleash, valuable insights, vibrant, vital.*

**The eras matter, because your reflexes are dated.** The guide tracks which words cluster
in which generation of model. If you write like 2023, you are detectable as 2023.

- 2023 to mid-2024: *delve, tapestry, testament, pivotal, intricate, meticulous, boasts,
  bolstered, garner, interplay, landscape, vibrant, crucial, additionally, underscore.*
- Mid-2024 to mid-2025: *align with, enhance, fostering, showcasing, highlighting,
  emphasizing, enduring, pivotal, underscore, vibrant.*
- Mid-2025 onward: *emphasizing, enhance, highlighting, showcasing*, plus the whole
  notability-and-coverage family in 37.3.

**Read this section as literally as possible.** The guide is emphatic on this point and it
is the part people get wrong. A word being overused by machines does **not** make its
synonyms suspect. *Underscore* is banned; *emphasise* in its ordinary sense is not
automatically wrong; *stress* and *show* and *mean* are fine. *Landscape* meaning a
photograph in landscape orientation is fine. *Key* meaning a cryptographic key is
obviously fine and appears two hundred times in this project. **Context decides. Do not
launch a thesaurus campaign against ordinary English**, because that produces the other
recognisable failure: prose that has been scrubbed until it reads as though it is hiding
something.

---

## 37.9 Copula avoidance

**Banned:** replacing *is* and *has* with *serves as, stands as, functions as, operates as,
represents, constitutes, marks, embodies, refers to, boasts, features, offers, maintains,
provides, delivers.*

Measured effect: usage of *is* and *are* dropped by over ten percent in academic writing in
2023, with no comparable movement before. The machine avoids the copula because *serves as*
sounds more considered. It is not more considered. It is three syllables of nothing.

| Machine | Human |
|---|---|
| "BBS+ serves as the signature scheme." | "BBS+ is the signature scheme." |
| "The gateway functions as a verifier." | "The gateway verifies." |
| "The credential features four attributes." | "The credential has four attributes." |
| "Selective disclosure refers to the ability to…" | "Selective disclosure means showing one attribute and hiding the rest." |

The *refers to* case deserves its own note. The machine uses it in an opening sentence as
though the slide were about the phrase rather than the thing. Your slide is about the
mechanism, not about the term for the mechanism. Write about the mechanism.

**Positively:** simple *is* and *has* constructions are documented as a marker of human
Wikipedia writing. Use them freely. A short declarative is not unsophisticated. It is the
register of every good technical paper ever written.

---

## 37.10 Vague connection and association

**Banned:** *in connection with, connected with, in association with, associated with,
related to, in the context of, with respect to, as it relates to* wherever a real
relationship word would do.

Newer models reach for these constantly. They are abstraction where a verb belongs.

> "The scheme is associated with privacy-preserving credential systems."

Associated how? Is it one? Does it implement one? Was it designed for one? Is it cited by
one? Every one of those is a different, checkable claim, and the machine picked the wrapper
that commits to none of them.

Replace with the actual relation: *is, implements, was designed for, is used in, is cited
by, causes, prevents, depends on, replaces.* If you cannot pick one, you do not know the
relationship and you must go and find out before the slide goes in the deck.

---

## 37.11 Negative parallelism

**Banned constructions:**

- "Not only X, but also Y."
- "It is not just X, it is Y."
- "This is not X. It is Y."
- "No X, no Y, just Z."
- "Rather than X, it Y."
- The reversed form: "prioritising X rather than Y."

This is the most stereotyped rhetorical move in generated text and it is now so recognised
that a single instance colours the whole slide. It reads as a correction of a
misapprehension the audience never had. Nobody in the room thought the thing was only X.
The construction invents a wrong belief so that it can dramatically overturn it.

> "BBS+ is not just a signature scheme, it is a privacy architecture."
> "The pairing is not merely expensive. It is the design constraint."

Delete the first half of both. What remains is the claim, and the claim was always the
point. "The pairing cost is the design constraint" is a strong sentence. Prefacing it with
a fake correction weakens it.

This one is worth extra vigilance because it feels like good writing while you are doing
it. It has rhythm. It sounds like emphasis. It is the machine's favourite costume.

---

## 37.12 The rule of three

**Banned as a default:** adjective, adjective, adjective. Short phrase, short phrase, and
short phrase. Three bullets. Three columns. Three challenges. Three benefits.

Three is not wrong. Three *by default* is wrong, and the default is what a language model
has. The guide notes that the triple is used specifically to make a superficial analysis
look comprehensive, which is exactly what a three-column slide of abstract nouns does.

Count the things. If there are two, write two. If there are five, write five and let the
slide be uneven. **Uneven is the signature of counting; even is the signature of
generating.** A deck in which every list has three items is a deck nobody counted anything
in.

The same applies to structure. Three sections. Three slides per idea. Equal module lengths.
Real material does not arrive in equal portions.

---

## 37.13 Headings

Four separate failures, all common, all instantly visible.

**Title Case.** Machines capitalise every main word in a heading. Sentence case is correct
for a technical deck and is what every serious journal uses. "Threshold issuance is the
open problem", not "Threshold Issuance Is The Open Problem". All-caps is worse still and is
banned outright elsewhere in this document (3.2).

**The title repeated as a heading.** The machine prints the deck title as a heading on the
first content slide because it does not know the title slide exists. Check slide one.

**Headings that contain only headings.** A section header followed immediately by a
subsection header with no content between them. On a deck this is the section-divider slide
followed by another section-divider slide, and it is two slides of nothing.

**Level skipping and level-one abuse.** Starting at level three, or setting every heading
at level one. In a deck this shows up as a header that is visually indistinguishable from
the deck title, or a subheading that outranks the header above it. There is one header size
in this system, defined in Metrics, and headers appear once per idea. See Part 8.

---

## 37.14 Boldface

**Banned:** bold on any phrase inside body prose on a slide.

The machine bolds mechanically, in a "key takeaways" pattern inherited from readmes, sales
decks, and listicles. It will bold every instance of a chosen term. On a canvas of thirty
words, bolding six of them means the audience reads six words, and they will be the six the
machine picked, not the six that matter.

The exceptions are narrow and exhaustive:
- a callout label, which is set in the sans face at eleven and a half points and is not
  bold prose but a tag;
- a table header, same treatment;
- nothing else.

If a phrase needs emphasis, the presenter emphasises it with their voice. That is what a
presenter is for. Typographic emphasis on a slide is a substitute for a person who has not
decided what they are going to say.

---

## 37.15 The bold-lead bullet list

**Banned:** the list where every item is a bullet, then a bold phrase, then a colon, then a
sentence.

> - **Scalability:** The system handles large deployments.
> - **Security:** Cryptographic guarantees are maintained.
> - **Efficiency:** Operations complete quickly.

This is the single most recognisable generated-document artefact in existence. It is a
readme. It is a pitch deck. It is not a technical talk. Every one of those three lines is
also empty by 37.1's test, which is not a coincidence: the format exists to make emptiness
look organised.

If the material is genuinely three parallel labelled items, it is **a table**, with a
header row, in the table slot of a template built for it, with numbers in the second
column. If it does not survive being turned into a table with numbers, it was not content.

---

## 37.16 Em dashes

**Banned in slide prose.** Use commas, parentheses, colons, or a full stop and a second
sentence.

Read the following twice. **A July 2026 study of contemporary models found that of all of
them, Claude was the one that used em dashes more than professional writers do. ChatGPT
used them less.** The habit under discussion is specifically, measurably, yours. Other
models have been tuned away from it. You have not been, and the audience calibrated their
detector on everyone else.

Two aggravating factors from the guide. Machine em dashes are usually **spaced**, contrary
to the typographic convention most human em-dash users follow. And they cluster in
"punched-up" sales rhythm, over-emphasising a clause or a parallelism, which means they
co-occur with 37.11 and 37.5 and make both worse.

The audit script flags every em dash in prose. It is not a suggestion.

---

## 37.17 Emoji

**Banned. Every one. Everywhere.** Not in a heading, not before a bullet, not as a bullet,
not in a presenter note, not in a commit message, not in a report to the user.

There is no technical talk in which an emoji in front of a section header is correct. The
guide's examples of this pattern are user pages and talk-page rants, which is the company
you are keeping when you do it.

The one carve-out in this whole project is the meme slide, which is a **sourced image with
a credit line**, used at most a few times in a long deck, and which is a photograph or a
published image, not a pictograph substituting for punctuation. See Part 24 and the
Aside component, which refuses to render without a credit.

---

## 37.18 Decorative tables

**Banned:** the two-row, two-column table that exists because a table looks organised.

The guide flags machines producing small unnecessary tables for material that is one
sentence of prose. On a slide this is worse: a table draws the eye harder than anything on
the canvas except a figure, so a decorative table spends the audience's most expensive
attention on nothing.

A table earns its slot when it has **at least three rows**, when the columns are
**comparable quantities**, and when the reader is meant to **scan down a column** and see a
pattern. Two facts are a sentence. A label and a number are a Stat block. Neither is a
table.

---

## 37.19 Curly quotes and apostrophes

**Use straight quotes and straight apostrophes** in every file in this project: markdown,
Vue, Python, CSS, and slide prose.

The guide is careful that curly quotes alone prove nothing, because typesetting systems and
word processors produce them. That carefulness does not help you, for a specific reason: in
a repository of code, a curly apostrophe is a **bug**. It breaks string literals, it breaks
grep, it breaks the audit script's substring matching, and it survives into rendered output
looking subtly inconsistent with the KaTeX primes and the mono face. The typographic
argument is a wash. The engineering argument is one-sided.

Applies to: `'` not the curly apostrophe, `"` not the curly pair, `...` not the single
ellipsis character, `-` not an en dash in ranges written in code. Ranges in rendered prose
may use an en dash where a real range is meant.

**Do not fix these with a blind sweep over source files.** Replacing every curly apostrophe
with a straight one across a repository will, the first time you try it, walk into a
single-quoted Python string containing the word *document's* and terminate the literal
early. That happened here, in `pdf_figure_extractor.py`, and produced an unterminated-string
SyntaxError in a 1,500-line file that had been working for a week. Sweep prose files
directly; in source files, find the occurrences, look at each one, and reword rather than
substitute. Then run `python3 -c "import ast; ast.parse(open(f).read())"` over every file you
touched, because a sweep that breaks a parser is a worse outcome than the typography it
fixed.

---

## 37.20 Thematic breaks

**Banned:** `----` or `***` between sections of a document, and the horizontal-rule slide
in a deck.

Machines insert a rule between every section because Markdown output habits carry over.
Whitespace and a header do the same job without drawing a line across the canvas. In this
project the only rule on a slide is the one-pixel border under a table header.

---

## 37.21 Chat residue: text addressed to the user

**Banned in any file that ships:** *I hope this helps, Of course!, Certainly!, Great
question, You're absolutely right, Would you like me to, Let me know if, Feel free to, Here
is a, Here's a detailed breakdown, I've gone ahead and, As requested, Below you'll find.*

This is correspondence. It belongs in the conversation, not in a slide, not in a presenter
note, not in a code comment, not in a markdown deliverable. The field guide's examples are
of people pasting an entire chatbot reply into an encyclopedia, preamble and all, and it is
funnier from the outside than it will be when it happens in your deck.

**Where it actually leaks in this project**, in order of likelihood:

1. Presenter notes. A note is what the presenter says to the room. It is never addressed to
   the person who asked for the deck.
2. Planning markdown. A plan is a specification, not a letter.
3. Code comments explaining what you did for the user rather than what the code does.
4. The bottom of a generated report, offering further help.

Grep for `Would you like`, `Let me know`, `feel free`, `Here's a`, and `I hope` before
shipping anything. They are all in the audit list.

---

## 37.22 Knowledge-cutoff disclaimers and invented absence

**Banned:** *as of my last update, based on available information, while specific details
are limited, details are not widely documented, information on this is scarce, the sources
provided do not specify, it is likely that, presumably, appears to maintain a low profile.*

Two distinct sins here and the second is much worse.

The first is the disclaimer itself, which is conversational hedging in a document that
should state facts or omit them.

The second is what the guide identifies precisely: **the claim that information does not
exist is itself a fabrication.** When a model cannot find something, it does not know that
the thing is undocumented. It knows that it did not find it. Writing "this is not publicly
documented" asserts a fact about the world that was never checked, and models routinely
follow it with speculation about what the missing information "likely" is, which is
invention presented as inference.

**On a slide there is no version of this that is acceptable.** You either have the number,
in which case print it with its source, or you do not, in which case the slide does not
exist. There is no third slide that says the number was hard to find.

If a genuine gap in the literature is the point you are making, that is a strong slide, and
it requires evidence: name the surveys you checked, give the year, and say what they cover.
"No published measurement of BBS+ on Cortex-M4 as of 2026, checked against the four surveys
below" is a finding. "Details are limited" is a shrug.

---

## 37.23 Placeholders

**Banned in anything that ships:** `[Your Name]`, `[Insert X here]`, `PASTE_URL_HERE`,
`2026-XX-XX`, `TODO: add citation`, `<!-- add if available -->`, `Lorem ipsum`, `TBD`,
`Figure X`, `[citation]`, an empty `src=""`, a caption that says "caption".

The guide's examples are of people who forgot to fill in the blanks, and it is the most
mechanically detectable class in the whole document because a regex finds it.

In this project the specific failure modes are: a figure slot with a path to a file that
was never downloaded, a Refs block with a placeholder citation, and a Kt component with an
empty formula. The framework raises on the last two by construction. Run the audit for the
first.

**The same reflex invents structure that does not exist.** The field guide records machines
hallucinating templates, infobox types and category names that sound plausible and are not
real. Your version is a Vue component nobody wrote, a template name that is not one of the
28, a slot name that template does not have, and a CSS class that is not in the generated
stylesheet. Every one of those fails silently in a browser: an unknown component renders as
nothing, an unknown class does nothing, and the slide simply comes out empty or unstyled
with no error anywhere. The framework's validator catches the template and slot cases and
tells you the real names. Nothing catches an invented component but reading the render.

---

## 37.24 Markdown leaking into a language that is not Markdown

The guide's version is machines writing Markdown into wikitext. **Your version of this bug
is documented at length in 6.1a and it has already cost this project a rebuild**: markdown
emitted inside a raw HTML block, where the markdown renderer does not run, so a table prints
its own pipes and a dollar span prints its own dollars.

The general rule, which subsumes both: **know which language the text you are emitting will
be parsed by, and emit that language.** Inside a `<div>` in a Slidev slide, that language is
HTML. In a wiki, it is wikitext. In a `.py`, it is Python. Never assume the formatting
conventions of a chat window apply to the file you are writing.

Symptoms in this project: literal `**bold**` on a rendered slide, a literal `|` table, a
literal `$` formula, a bullet printed as a hyphen, and a `<p>` tag printed as text because
a blank line closed the HTML block and a four-space indent made the next line a code block.

---

## 37.25 Tool markup residue

If any of the following literal strings appears in a file in this project, the file was
pasted out of a chat window without being read, and it must be regenerated from scratch
rather than patched:

```
:contentReference[oaicite:      oai_citation             turn0search     turn0image
turn0news       turn0file       attributableIndex        [cite:
[span_1](start_span)            (end_span)               grok-card data-id
grok_render_citation_card_json  【85†L                    [attached_file:
[web:1]         ppl-ai-file-upload                       :::writing{variant=
utm_source=chatgpt.com          utm_source=openai        utm_source=copilot.com
referrer=grok.com               ↩
```

The guide calls these unambiguous, and they are: none of them has an innocent explanation.
The UTM parameters deserve a specific note because they are the one that will actually
happen here. When you find a source through a search tool and copy its URL, **strip the
tracking parameters before it goes in a Refs block or the download ledger.** A citation
carrying `utm_source=chatgpt.com` on a slide in front of a room is the single most complete
way to lose an audience that this document describes.

Audit for all of them. They are in the script.

---

## 37.26 Fabricated and half-checked citations

This is the section where the consequences stop being aesthetic.

**A citation you did not open is a fabrication.** Not a risk of one. Language models
generate references that are structurally perfect and factually invented: real journal, real
volume format, plausible title, DOI that resolves to something else entirely. The guide's
worked example has an author who had been dead for thirty years at the purported date of
publication.

The specific checks, all of which are cheap:

- **DOIs.** Resolve it. A DOI that leads to an unrelated paper is the classic signature,
  because the format is checksummed but the content is not.
- **ISBNs.** They have a checksum. An invalid one is near-proof of invention.
- **Links.** Open it. Several dead links in one new document, none of them in the Internet
  Archive, means they were never alive.
- **Book citations with no page number.** The machine's default. A page-less book citation
  cannot be checked, which is precisely why it gets generated. Give the page.
- **Book citations with a page number that does not contain the claim.** Also common. If you
  cite a page, you have read the page.
- **Named references declared and never used.** A list of sources at the bottom that nothing
  points to means the references were produced separately from the text.
- **Access dates older than the work.** A deck built this week whose citations carry an
  access date from last year means the citations were carried in from somewhere, not
  checked. The download ledger stamps the real date; use it.

**In this project the rule is stricter than the guide's**, because a slide has room for one
citation and it is on screen for a minute: every figure carries the source it was extracted
from in the download ledger, every number carries a table or figure number, and nothing is
cited that was not opened. The harvester writes the ledger for exactly this reason. Use it.

---

## 37.27 Process narration and self-congratulation

The guide's edit-summary section translates directly to commit messages, planning
documents, and reports back to the user.

**Banned:**

- Canned assurance of compliance: "ensured adherence to the style guide", "improved
  neutrality and verifiability", "in line with best practices". A human writes "fixed the
  table overflow on slide 12", which is shorter and says more.
- Announcing what was **preserved**: "while preserving the existing citations", "retaining
  the original structure". Nobody mentions the parts they did not touch. This construction
  exists only because a machine was told to change X and not Y, and is reporting compliance
  with its instructions.
- Emphasising that content is **sourced** rather than saying what it says: "added sourced
  content on threshold issuance" instead of "added the 1/(x+e) obstruction and its
  citation".
- Itemised lists of the guidelines you followed.
- Restating the request back before answering it.

This matters here for a practical reason beyond style. **A report that narrates process
instead of results is how a claim of completion goes unchecked.** "Reviewed every slide"
is a process claim. "Rendered all 47 at 130 dpi and read them; slides 12 and 33 overflow"
is a result. This project has already had one failure of exactly that kind, recorded in
Part 11, and the rule that came out of it stands: a contact sheet of thumbnails is not
verification, and saying you verified is not verifying.

---

## 37.28 What human technical writing actually looks like

Prohibitions alone produce scrubbed prose, which is its own tell. Here is the positive
target, taken from the same guide's list of markers that are **more** common in human
writing than machine writing.

**Use simple copulas.** *is, are, has, was.* Freely and often.

**Use plain verbs over stiff ones.**

| Write | Not |
|---|---|
| wrote | authored |
| used | utilised |
| moved | relocated |
| tried | attempted |
| showed | demonstrated |
| built | constructed |
| started | commenced, embarked upon |
| died | passed away |
| about | approximately, in the region of |
| enough | sufficient |
| use | utilisation |

**Make definite statements when they are true.** *is the only, was the first, the fastest
known.* Machines hedge these into vapour because a hedge is never wrong. A talk that never
commits to anything is a talk with no thesis. If BBS+ is the only scheme in the comparison
that gives unlinkable presentations, say "the only". Then be ready to defend it.

**Use ordinary hedges where genuine uncertainty exists.** *probably, roughly, tends to,
about, we think, it looks like.* These are markers of human writing, not weakness. The
machine register avoids them because it never distinguishes what it knows from what it
inferred. You must. "Roughly 77,000 field multiplications" is honest. "77,143 field
multiplications" from a rough estimate is a lie with a decimal point.

**Let a wordy construction stand when it is natural.** *as a result of, in order to, the
fact that.* Do not hunt these. Over-compressed prose is as detectable as padded prose and
reads as though something is being concealed.

**Vary sentence length violently.** Four words. Then a sentence that runs long because the
idea it carries genuinely has three parts and breaking it up would sever them. Machine prose
has a narrow, even rhythm. Human prose does not.

**Use the specific noun.** Not "the cryptographic operation" but "the pairing". Not "the
research community" but "Boneh and Shoup". Not "significant overhead" but "3.2 ms".

---

## 37.29 What is NOT evidence, and the over-correction trap

The guide devotes a section to ineffective indicators, and it matters here for one reason:
**over-correcting produces a different, equally detectable failure.** Do not do the
following in the name of sounding human.

- **Do not introduce grammatical errors.** Perfect grammar is not a tell. Many people write
  perfect grammar.
- **Do not scrub all formal vocabulary.** Formal and academic prose is not machine prose.
  The overuse is of *specific words*, not of register.
- **Do not avoid transitions.** *However, therefore, so, but* are ordinary English. Only the
  formulaic sentence-initial *Additionally* and *Moreover* are on the list.
- **Do not add deliberate mess.** Broken markup, inconsistent capitalisation, and stray
  syntax are not human authenticity; they are just bugs, and this document spends nine
  parts telling you to eliminate them.
- **Do not strip citations to look less machine-like.** Machines cite constantly now.
  Citing well is not a tell. Citing things you did not read is.
- **Do not mix registers to seem casual.** A slide that swings between clinical and chatty
  reads as unedited, which is a worse impression than reading as formal.

The correct output is not "text that fools a detector". It is **text with specific things in
it**. Those are different targets and only one of them survives an audience.

---

## 37.30 Voice drift, and one English

Two consistency failures, both of which mark a document as assembled rather than written.

**Voice drift across a deck.** The field guide notes that an editor's style shifts
detectably when they start using a model, and that a long-term user's output tracks whichever
generation of model they were using at the time. In a deck built module by module across a
long session, the same thing happens *within one artefact*: module one is terse and specific
because you were being careful, module five is padded because you were tired, module seven
has three-item lists because you had stopped counting. The audience reads the deck in one
sitting and feels the seam.

The check is mechanical and takes two minutes. Print the first sentence of every slide in
order and read the list. Sentence length, verb tense, and how often a number appears should
look like one person wrote them. Where the register changes, the later module is almost
always the padded one, because that is the direction fatigue runs.

```bash
grep -h "^    <p>" modules/*.md | sed 's/<[^>]*>//g' | cut -c1-90
```

**One English, chosen once.** Models default to American spelling unless told otherwise, and
will happily produce *behaviour* in one paragraph and *behavior* in the next, or *analyse*
beside *optimization*. A deck presented at an institution in the UAE, citing British and
American sources, drifting between the two, reads as unproofed.

Pick one at the start and write it in the plan. This project uses British spelling in prose
and leaves American spelling alone inside quoted titles, code identifiers, and library
names, because changing those would be wrong. The words that actually vary in a technical
deck are few: *analyse, behaviour, colour, generalise, labelled, licence, modelling,
normalise, optimise, organise, recognise, standardise*. Grep for the pairs before shipping.

---

## 37.31 The historical tells, which still leak

Older patterns, less common now, still produced under pressure and still instantly dating.

- **Didactic disclaimers.** *It is important to note, it is worth noting, it should be
  remembered, this may vary.* If it is important, state it; the meta-comment is a whole
  clause spent announcing that a fact is coming.
- **Summary and conclusion sections.** *In summary, in conclusion, overall, to sum up.* On a
  slide, banned outright. In a document, allowed only when the document is long enough that
  a reader genuinely needs one, which a planning markdown is not.
- **Refusal boilerplate.** *As an AI language model, I cannot.* If it appears in a file, the
  file was pasted, not written.
- **Truncation.** Output that stops mid-sentence because a limit was hit. Read the end of
  every file you generate. The framework's own build script would not have caught the
  missing paragraph on the Schnorr slide; a person looking at the render did.
- **Elegant variation.** Older models applied a repetition penalty and therefore reached for
  a synonym rather than repeat a term. In technical writing this is actively harmful: **a
  term of art must be the same word every time.** If it is a pairing, it is a pairing on
  every slide. Not "the bilinear operation", not "the mapping", not "the coupling". Naming
  one concept three ways teaches the audience there are three concepts.

---

## 37.32 Enforcement

None of this is reliable as a habit. Encode it.

```python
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
```

Run it on `modules/*.md`, on every planning document, on presenter notes, and on the report
you are about to hand back. A hit is not automatically a defect. A hit you cannot justify in
one sentence is.

**The allowlist is not optional and it is not cheating.** Run on a real forty-seven slide
cryptography deck, the first version of this script produced six hits: two genuine negative
parallelisms, one stray ellipsis character, and three false alarms. The false alarms were
*commitment to every attribute*, which is a Pedersen commitment, and *elevated access*,
which is what break-glass grants. Both are terms of art. Both would have been "fixed" by
anyone editing to a clean report, and both fixes would have made the slide wrong.

So write a `.slopignore` at the root of the deck, listing the domain vocabulary this subject
genuinely needs, and keep it short:

```
# terms of art in this deck, not puffery
commitment to
elevated
key
```

A long `.slopignore` means you are excusing rather than editing. Ten entries is a domain.
Fifty is an alibi.

**Two more things learned by running it, both of which will happen to you.**

*Never run the checker against its own source, or against this document.* Both contain every
banned string by definition, so both report hundreds of hits and the number tells you
nothing. The script skips itself; you must remember to exclude the rulebook.

*Never store the patterns as literal characters.* The first version of this script held a
literal em dash in the em-dash test. A project-wide sweep to remove em dashes then rewrote
the script along with everything else, silently turning the em-dash test into a hyphen test,
which reported 878 hits on a tree that had just been cleaned. The tool that drives a cleanup
is inside the blast radius of that cleanup. Use `"\u2014"`, and keep the escapes at the top
of the file where the next sweep cannot reach them.

---

## 37.33 The rule that subsumes all of it

Every prohibition in this part collapses into one instruction.

**Put a specific, checkable, attributed thing on the slide, and stop.**

A number with a unit and a source. A figure from a named paper with its figure number. A
name and a year. An equation with the symbols labelled. A measurement and what it forces
you to build. If the slide has one of those, it does not need *pivotal*, it does not need a
participle tail, it does not need a bold lead-in, and it does not need to be told it
represents a broader shift in the field.

If the slide has none of those, no amount of editing will save it, and the correct action
is not to rewrite the sentence. **It is to delete the slide and go and find the fact.**

---

# Appendix A · Bootstrap a new deck

```bash
mkdir -p deck/{modules,components,layouts,styles,public/figs,scripts}
cd deck

cat > package.json <<'JSON'
{
  "name": "deck", "private": true, "type": "module",
  "scripts": {
    "dev": "slidev --open",
    "build": "slidev build",
    "export": "slidev export --format pdf --timeout 150000",
    "check": "python3 audit.py"
  },
  "dependencies": { "@slidev/cli": "^52.0.0", "@slidev/theme-default": "latest",
                    "katex": "^0.16.0" },
  "devDependencies": { "playwright-chromium": "^1.40.0" }
}
JSON

npm install
# then: styles/index.css from Part 13.1, components/Kt.vue from Part 6.2,
# audit.py from Part 13.2, scripts/pixel_audit.py from Part 1.3
```

# Appendix B · The build script

```bash
#!/usr/bin/env bash
# ship.sh — nothing leaves without all four passes
set -euo pipefail
cd "$(dirname "$0")"

echo "1/4 source audit"
python3 audit.py

echo "2/4 build"
npx slidev build --out /tmp/deck-dist >/dev/null

echo "3/4 export"
npx slidev export --format pdf --output ../deck.pdf --timeout 150000

echo "4/4 pixels"
rm -rf /tmp/deck-px && mkdir -p /tmp/deck-px
pdftoppm -png -r 100 ../deck.pdf /tmp/deck-px/s
python3 scripts/pixel_audit.py /tmp/deck-px

echo
echo "now read every slide:"
cd /tmp/deck-px
for i in $(seq 0 30); do
  st=$((i*8+1))
  mapfile -t f < <(ls s-*.png | sed -n "${st},$((st+7))p")
  [ ${#f[@]} -eq 0 ] && break
  montage "${f[@]}" -tile 2x4 -geometry +4+4 -background gray35 "/tmp/sheet$i.png"
done
ls /tmp/sheet*.png
```

# Appendix C · Common LaTeX for technical decks

```
\mathbb{G}_1  \mathbb{Z}_p  \mathbb{F}_q      groups and fields
\;=\;  \;\stackrel{?}{=}\;                    asserted vs checked equality
\xleftarrow{\$}                               sampled uniformly
\Vert                                         concatenation
\prod_{i=1}^{L} h_i^{m_i}                     an indexed product
\frac{1}{x+e}                                 the reciprocal exponent
\bar{D}                                       the complement of a set
\pi_{SD}  \pi_{link}                          named proofs
\varepsilon                                   soundness error
\lambda                                       a slope, or a Lagrange coefficient
\approx_c                                     computational indistinguishability
\begin{aligned} a &= b \\ c &= d \end{aligned}  aligned derivation
```

In the component, single backslashes, always:

```html
<Kt f="e\big(A,\ X\cdot g_2^{\,e}\big) \;=\; e\big(B,\ g_2\big)"/>
<Kt block f="\begin{aligned} A^{x+e} &= B \\ e(A, g_2^{x+e}) &= e(B, g_2) \end{aligned}"/>
```

# Appendix D · Index of rules by symptom

| The complaint | Read |
|---|---|
| "the math is broken" | 6.1, 6.3, 17.1 |
| "things are overlapping" | 2.3, 17.2 |
| "it's cut off" | 2.2, 2.4, 17.3 |
| "the diagram is too small" | 5.3, 5.4, 17.4 |
| "the font is ugly / pasted-in" | 3.1, 17.8 |
| "the table font is massive" | 7.2, 3.3 |
| "why is it all caps" | 3.2 |
| "this slide is empty" | 8.2 |
| "it looks like marketing" | 4.4, 27, 37.5 |
| "this reads like AI" | 37, all of it |
| "remove the AI slop" | 37.0, 37.32 |
| "no em dashes" | 37.16 |
| "the citation is fake" | 37.26 |
| "why is everything three bullets" | 37.12, 37.15 |
| "the first slide is a different colour" | 4.4, 24.5 |
| "the references take up space" | 5.3 |
| "there are too many slides" | 8.4 |
| "the build fails" | 9.5, 9.6 |
| "there are blank slides" | 9.4, 17.6 |
| "the PDF is huge" | 17.10 |
