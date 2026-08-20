---
name: cognitive-slides
description: "Build technical teaching decks (maths, CS, security, engineering) that follow cognitive-load and assertion-evidence research instead of corporate slide defaults - claim headlines, one figure per slide, four cognitive units, no bullet walls, no AI filler, no accent stripes. Use this skill whenever the user asks for slides, a deck, a lecture, a course module, teaching material, or an explainer, and especially when they complain that slides look generic, templated, AI-generated, corporate, or 'like slop', or when they ask for diagram-heavy or human-feeling educational material. Also use it to audit or fix an existing .pptx against these standards."
---

# Cognitive slide engineering

Most decks fail for one reason: they are documents that got projected. This skill builds
the other thing — a sequence of claims, each proved by a figure, paced so the material has
somewhere to land. It encodes 300 rules distilled from cognitive load research,
assertion-evidence studies, information design, and the mnemonic tradition that predates
all of it.

## Read this first

`references/cognitive-basis.md` — the six findings the rules are derived from, plus the
places where the rules are genuinely contested and when to break them. Read it once per
project, not once per slide. If you skip it you will apply the rules where they misfire:
to expert audiences, to read-alone handouts, and to charts where minimalism costs recall.

## The workflow

### 1. Establish the frame before writing any slide

Three questions, and the answers change everything downstream:

- **Projected or read alone?** Projection means a 24pt body floor and a speaker carrying
  the elaboration. A handout deck means a 17pt floor and the slide carrying more of the
  load. Most course decks are secretly handouts. Decide explicitly, then pass
  `bodySize: 17` to the kit and `--handout` to the auditor if so.
- **Novice or practitioner?** The scaffolding here — worked traces, integrated labels,
  step-by-step reveals — helps novices and measurably hurts experts (expertise reversal).
  For a senior audience, cut the traces and hand them the problem.
- **What is the exit test?** Write the checklist of things the learner must do unaided
  before you write slide one. Every slide either serves an item on that list or is cut.

### 2. Write the claim spine

Before any layout, write the ordered list of headlines — one sentence each, each a
falsifiable claim. This is the deck. If two adjacent claims are the same claim, merge them.
If a claim has no figure that could prove it, you do not understand it yet.

A claim headline states what is true, not what the topic is:

- not "Introduction to Pointers" → **"A pointer is an integer with a promise"**
- not "Big-O Notation" → **"Big-O throws away everything except the growth"**
- not "Buffer Overflows" → **"Byte 65 lands on the saved return address"**

`references/banned-language.md` has the full conversion table, the banned filler
inventory, and rewrites for the twenty canonical textbook sentences.

### 3. Choose the figure for each claim

Each slide gets exactly one dominant figure that *proves* the headline — not one that
decorates it. The test: could a learner infer the headline from the figure alone?

`references/figure-recipes.md` is the catalogue — vectors, transformations, byte columns,
stack frames, handshakes, exploit paths, complexity crossovers, clock arithmetic — with the
kit call for each and the anti-patterns to avoid.

When you do not know what the figure should look like, mine the literature instead of
inventing it. Three scripts turn a corpus into a shortlist:

```bash
python scripts/fetch_papers.py --categories cs.CR --from 2401 --to 2607 --out pdfs/
python scripts/pdf_figure_extractor.py pdfs/ -o figures/ --dpi 400 -j 8
python scripts/triage_figures.py figures/ -q "buffer overflow stack frame"
```

Then place the winner with its credit attached. `--emit-js N` writes the call for you:

```bash
python scripts/triage_figures.py figures/ -q "stack frame overflow" --emit-js 1
# K.figure(s, { path: 'figures/fig3.png', x: 1.0, y: 2.0, w: 6.4,
#               credit: 'Figure 3, ..., arXiv:2601.01234, CC BY' });
```

`K.figure()` sizes the image at its true aspect ratio and renders the attribution beneath
it in the same call, at the sanctioned 14pt, so credit cannot be forgotten or drift away
from the image. The auditor warns (`SRC-01`) on any placed figure with no attribution.
Using published figures with clear credit is standard practice for teaching and is right
for anything a redrawing would fake — measurements, photographs, real traces. Redraw when
the *structure* is the lesson and you want it in your own visual language.
`references/figure-sourcing.md` has the pipeline, the licence table, and how the scope
narrows once the deck leaves the room.

### 4. Build with the kit

`assets/deck_kit.js` is a pptxgenjs layer where the rules are the defaults. Copy it next
to your generator and require it. It has no function that draws an accent stripe, its code
blocks throw past ten lines, and its headline slot warns when you exceed nine words.

The palette is semantic, not decorative: `accent` (red) is the one critical path per
slide and, on a security deck, means compromised; `code` (blue) is for keywords only, so
red never leaks into syntax highlighting; `verify` (sage) marks a proof that closed or a
handshake that authenticated; `mute` is strokes and `muteText` is anything read. Every
default passes 7:1 contrast, which is why the red is `A81A1A` and not something brighter.

```js
const K = require('./deck_kit');
const d = K.deck({ bodySize: 24 });   // headers 36pt, 8px grid via K.snap()

const s = d.page('Rows meet columns, one dot product per cell');
K.matrix(s, { x: 1.0, y: 2.6, vals: [[1,2],[0,3]], name: 'A', mark: { row: 0 } });
K.matrix(s, { x: 3.2, y: 2.6, vals: [[4,1],[2,0]], name: 'B', mark: { col: 0 } });
K.matrix(s, { x: 5.4, y: 2.6, vals: [[8,1],[6,0]], name: 'C', mark: { row: 0, col: 0 } });
K.body(s, 1.0, 4.4, 6.0, 'C[0][0] = 1x4 + 2x2 = 8', { mono: true, size: 20 });

K.checkpoint(d, 'What is C[1][0], and which row and column produced it?');
d.save('/mnt/user-data/outputs/linear-algebra.pptx');
```

Available: `page` `body` `label` `panel` `box` `arrow` `seg` `axes` `matrix` `byteColumn`
`nodeChain` `timeline` `codeBlock` `mathImage` `breakSlide` `checkpoint` `step` `dim`
`cite` `verified` `snap`.

Past about six nodes, stop hand-placing and let Graphviz do the layout:

```bash
python scripts/render_graph.py --edges "client>proxy,proxy>app,app>db" --mark app --out figs/arch.png
```

It emits a transparent 300dpi PNG in the deck palette; place it with `mathImage`.

**Maths must be real LaTeX.** pptxgenjs cannot typeset it, so render to transparent PNG
first and place with `mathImage`:

```bash
python scripts/render_math.py "\nabla_\theta L(\theta) = \begin{bmatrix} 2 & 1 \\ 0 & 1 \end{bmatrix}" figs/grad.png
```

The script uses pdflatex when it is available (full amsmath: `bmatrix`, `align`, `\pmod`)
and falls back to matplotlib mathtext when it is not. Better still, derive and verify the
expression in SymPy and pass `sp.latex(expr)` straight in — then the equation you rendered
and the equation you checked are the same object.

Improvised Unicode (`∇θ L(θ)`) breaks alignment, renders inconsistently across machines,
and looks exactly like what it is. Matrices are the exception — draw those as real cells
with `K.matrix` so individual entries can be marked.

### 5. Pace the sequence

- Section breaks: `K.breakSlide` — dark, full bleed, marks a conceptual shift.
- Recovery: `K.breakSlide(d, { blank: true })` — a blank dark slide, deliberately empty, so
  the last idea consolidates instead of being overwritten.
- Retrieval: `K.checkpoint` — a question with the answer absent. These are the slides that
  produce durable memory; a deck with none is a deck that will be forgotten.

Roughly one checkpoint per five to seven content slides, always after a hard idea, never
after an easy one.

### 6. Audit before shipping

```bash
python scripts/audit_deck.py deck.pptx            # or --handout
python /mnt/skills/public/pptx/scripts/office/validate.py deck.pptx
```

The auditor checks what a script can settle: banned filler, topic-phrase headlines,
text-only slides, accent stripes, word counts past the budget, type below the floor, code
blocks past ten lines, placeholder tokens, WCAG contrast against the *effective*
background, saturated-cyan text, more than two saturated hue families on one slide,
headers under 36pt, justified paragraphs, text frames off the 8px grid, slide transitions,
and any canvas that is not 16:9. Errors must be fixed. Warnings are places to
look, not verdicts.

Then render and *look at every slide* — the auditor cannot see overlap, collision or
misalignment:

```bash
python /mnt/skills/public/pptx/scripts/office/soffice.py --headless --convert-to pdf deck.pptx
pdftoppm -jpeg -r 100 deck.pdf slide && ls "$PWD"/slide-*.jpg
```

## Tools beyond the kit

Figure sourcing has its own three-script pipeline — see `references/figure-sourcing.md`
and the fetch / extract / triage commands in step 3.

`references/toolchain.md` covers 50 tools grouped by job — Manim when motion is the
content, Reveal.js for web decks, Typst for print handouts, SymPy for verifying the maths
before it ships, Scapy/Capstone/Pwntools for producing real bytes on security slides — with
a note on which are preinstalled here and a minimal install list. Read it when the figure
you need is outside what `deck_kit.js` draws, or before choosing a non-`.pptx` target.

## The rules

`references/rules.md` holds all 400, in forty clusters of ten, each cluster prefaced by
the reason it exists. Sections A–E are structure, language and pacing; F–H are chromatic
engineering, spatial scaling and grid discipline, and note where they duplicate or
contradict an earlier rule. Read the cluster relevant to what you are building rather than the
whole file — the maths clusters when building maths slides, the security clusters when
building security slides.

If you internalise nothing else, these seven generate most of the rest:

1. **One claim per canvas.** No claim, no slide.
2. **Adjacency.** What must be understood together must be seen together.
3. **One critical path.** Exactly one accent-coloured thing per slide.
4. **Subtract until it breaks.** Ink must do work.
5. **Ground abstraction in execution.** Formula next to the code that runs it.
6. **Pace for recovery.** Consolidation happens in the gaps you leave.
7. **Compress the slide, elaborate with the voice.** Never both.

## Building at scale

For a large deck (50+ slides), build in modules of 20–30 and audit each before continuing.
One generator file per module, sharing one `deck_kit.js` and one palette object, so the
visual language stays identical across the course. Merge at the end, or ship modules
separately — a 300-slide file is unpleasant to edit and nobody reads it linearly anyway.

Keep the claim spine in a plain text file alongside the generators. When the course changes,
the spine changes first and the slides follow.

## Failure modes observed in practice

These are not hypothetical. Each one was committed while building a real deck with this
skill, caught only at full-resolution review, and each has a mechanical remedy.

**Drawing a figure that already exists.** The largest failure by a wide margin. Before
drawing anything, search the downloaded sources for the published version. Costello's
*Pairings for Beginners* has correct elliptic-curve addition, doubling, torsion structure
and separate type-1..4 pairing figures. Boneh & Shoup have Schnorr's identification
protocol and a Sigma-protocol execution. Thaler has Fiat-Shamir. A hand-drawn substitute
is worse in every dimension: less accurate, uncited, and it costs the author hours.
Garner, Alley & Wolfe (2012) found almost half of research slides carry no visual evidence
at all — and a labelled rounded rectangle is not visual evidence, it is a word in a box.

**Rule: run `pdf_figure_extractor.py` over every source before authoring, grep the caption
slugs for the concept, and only draw when the search returns nothing.**

**Sparse slides mistaken for rigorous ones.** "45% empty" is a ceiling on clutter, not a
target to hit. Three boxes and a caption on a widescreen canvas is an empty slide wearing
a minimalist costume. For an expert audience, density of *information* is the goal; the
expertise-reversal note in `cognitive-basis.md` already says the scaffolding should come
out for senior rooms, and what should replace it is more evidence, not more whitespace.

**Decoration that survived because it was semantic in principle.** A palette with an
accent colour invites accent-coloured arrows, tinted panels and filled boxes on slides
where nothing is being distinguished. If the slide has no state change, no scope jump and
no mutation, it gets no colour at all. Most slides in a scientific deck are black on white
with one rule under a table header.

**Writing a justification for breaking a rule.** A fifteen-item grid shipped with a
speaker note arguing it was an earned exception. If the note has to argue, the rule is
being broken. Move the list to a handout.

**Thumbnail verification.** Contact sheets at 40dpi hide clipped text, overlapping labels,
struck-through charts and off-canvas geometry. They are useful for spotting rhythm and
nothing else. **Verification means rendering at 100dpi or higher and reading every slide.**
Never write "I checked every slide" on the basis of a contact sheet.

**Geometry authored by eye.** Points placed on a curve by guessing sit off the curve. If a
figure asserts a mathematical relationship, compute the coordinates from the relationship
and assert the result in a test before rendering.

## What this skill will not do

It will not make a deck impressive-looking on its own — that is not the target. A deck built
this way looks plain, technical, and slightly austere. That is correct. The measure is
whether someone who sat through it can do the exit-test list unaided, and every rule here
is subordinate to that.
