---
name: teaching-and-slides
description: >
  Build educational content that teaches instead of decorating: slides, lesson pages, course
  notes, technical explainers, tutorials, README walkthroughs. Enforces the two published
  evidence-based frameworks — Assertion-Evidence (Penn State) and Tufte's data-ink / high
  signal-to-noise rules — on top of a full pedagogy playbook (discovery arc, cognitive load,
  earned formalism, embodied metaphor, pacing). Also carries the anti-pattern catalogue for
  machine-generated teaching material (aesthetic blindness, monotone cadence, sycophancy,
  cognitive surrender, hidden provenance), a nine-register visual style catalogue with explicit
  scope limits, a Slidev generation architecture, and two working source pipelines: figure
  extraction from PDFs via figurehead, and bulk arXiv corpus acquisition. Use whenever the task
  is to explain, teach, present, or turn source material into a lesson.
---

# Teaching & Slides

One rule governs this file:

> You are not covering a topic. You are reconstructing the discovery of an idea inside someone
> else's head, so that when the formal statement arrives it feels inevitable.

Everything below is a corollary. When two rules conflict, return to that sentence.

**Read order.** Part 0 is the structural law and is non-negotiable. Part 1 is the reasoning
behind it. Parts 2–3 are the failure catalogue and the machine checks. Parts 4–7 are
implementation: layout, visual register, and where source material comes from.

---

## Part 0 — The two golden frameworks

These are published, evidence-based, and used across STEM faculties. They are the opposite of
corporate slide design. They override every aesthetic preference in this document.

### 0.1 Assertion-Evidence (Penn State, Alley et al.)

**Every slide carries one full-sentence assertion at the top. The body is evidence only.**

| Banned as a headline | Required instead |
|---|---|
| `Introduction` | `Cache misses, not branch misprediction, dominate this workload.` |
| `Results` | `Quantizing before pruning destroys the weight relationships pruning needs.` |
| `The Squeeze Theorem` | `x² sin(1/x) reaches a limit at 0 without ever settling down.` |
| `What is a monad?` | (a question is not an assertion — state the claim) |

Rules:

- The assertion is a **claim that can be true or false**, in one sentence, ≤ 15 words.
- Bold the load-bearing phrase inside it.
- The body below is **evidence**: a graph, a derivation, a labelled diagram, real code, a table.
  Not a restatement of the assertion in bullets.
- No bulleted lists of prose. A bullet list is what you write when you have not decided what the
  slide claims. If you cannot state the claim, the slide is not ready.
- One quiet closing line — the **footnote**: an edge case, a constraint, a boundary. ≤ 12 words.

The slide block, in text form:

```
[N · TOPIC TAG]
ASSERTION:  One full sentence. A claim. ≤15 words. **Core insight bolded.**
EVIDENCE:   Code block, equation, plotted data, or labelled ASCII/SVG diagram. Nothing else.
FOOTNOTE:   One constraint, edge case, or physical limit. ≤12 words.
```

**Why this works.** Slide titles are the most-read text in any deck and the least-used. A topic
label spends that attention on nothing. An assertion spends it on the actual finding, and forces
the author to know what the slide is for before designing it.

### 0.2 Tufte — maximize the data-ink ratio

**Erase every pixel that does not carry information.** Then erase the redundant ones.

Delete on sight:

- decorative rules, boxes, frames, drop shadows, gradients, glows
- background images and textures behind text
- chart junk: 3-D bars, moiré fills, gridlines heavier than the data, duplicated axis labels
- icons that repeat the adjacent word
- colour used for variety rather than meaning
- logos on every slide

Keep, and spend the freed attention on:

- whitespace — it is not empty, it is the instruction *look here, not there*
- direct labelling on the mark itself, in place of a detached legend, whenever the marks separate
- one accent hue with a fixed meaning, held for the whole deck
- small multiples: repeat one chart shape across conditions rather than one dense composite

The test: cover the caption. If the graphic still argues the assertion, the ink is earning its
place. If the graphic only makes sense once the words explain it, it is illustration, not
evidence — cut it or fix it.

### 0.3 Where 0.1 and 0.2 conflict with visual style

They do conflict, and this file does not pretend otherwise.

Tufte's rule formally forbids ornament. Several named visual registers in Part 6 — Memphis, Y2K,
Brutalism — **are ornament by construction**. They cannot be made Tufte-compliant; the decoration
is the register.

The scope boundary:

- **Instructional and technical material — the default — obeys Part 0 absolutely.** Lecture
  slides, course notes, docs, conference talks, anything a student must learn from, anything that
  will be projected in a badly lit room.
- **Part 6 is a register library** for the exceptional case where visual identity is itself the
  brief: a poster, a cover, a title card, a style study. Each entry there names its legitimate
  use and its malpractice case.

If you are unsure which case you are in, you are in the first one.

---

## Part 1 — The pedagogy underneath

### 1.1 The Juice Rule — depth before breadth

Teach the essential 20% that unlocks 80% of the understanding. Everything else is reference.

- A page that lists every fact about a topic teaches nothing. A page that teaches the one core
  insight and its immediate consequences teaches everything.
- Every paragraph must earn its place: *what does the reader lose if I cut this?* If the answer is
  "nothing important," cut it.
- Breadth is fine **if** each item gets the full treatment — what it is, why it works, a real
  example, how it fails. A survey of five one-line definitions is not breadth, it is a table of
  contents wearing a costume.

Anti-pattern — **curriculum bloat**: a syllabus lists sub-topics (`cd, ls, pwd, tree, find`) and
the writer mechanically covers each. Instead: find the core story connecting them, teach that with
concrete examples, let the sub-topics appear as tools the reader needs along the way, and put the
full list in a reference block at the end.

Final test: could a reader who understood this **do something they could not do before**?

### 1.2 The discovery arc

```
 1. Wonder            open with a question, mystery, or concrete artifact
 2. Stakes            why anyone should care
 3. Concrete example  one specific instance, never the general case first
 4. Naive attempt     try the obvious thing
 5. Failure           show exactly why it breaks
 6. Tension           "so how could this possibly work?"
 7. Visual intuition  the picture, before the symbols
 8. Mechanism         the actual idea, revealed gradually
 9. Formalization     the equation or code, as compression of what they now believe
10. Generalization    the same shape in another domain
11. Edge cases        where the mental model fails
12. Loop closure      return to the opening question and answer it
```

**Loop closure is the single most-skipped technique.** Open with a question, develop the idea, and
at the end return and answer it. Without it a lesson does not end — it stops.

**Cold open** must do one of: pose an impossibility; show a paradox; reveal that three things are
secretly one thing; make a familiar thing strange; or put a real artifact on the table (a real
CVE, a real paper, a real crash) and say *by the end you will understand this.*

Never open with a learning objective. Never open with an outline. Both kill curiosity, and the
"By the end of this module, learners will be able to…" register is the clearest tell of material
nobody wanted to write.

### 1.3 Cognitive load

Working memory holds about 4±1 chunks. This is a biological ceiling, not a style preference.

| Load type | What it is | What to do |
|---|---|---|
| Intrinsic | The material's real difficulty | Cannot remove. Reduce by chunking. |
| Extraneous | Cost imposed by bad presentation | Eliminate ruthlessly. Every layout choice fights this. |
| Germane | Cost of building the mental model | Maximize. This is the productive work. |

Consequences:

- **One new idea at a time.** Two at once means neither is held.
- **Chunking is teaching.** A consolidated concept becomes one unit and frees a slot. The arc in
  1.2 exists to build chunks the reader can later treat as primitives.
- **Anchor new to old.** A concept tied to something the reader already owns is far cheaper than a
  free-floating one.
- **The one-leap rule.** Between consecutive sections the cognitive distance must be small enough
  to step across. Diagnostic: could a reader who just understood section N predict roughly what
  section N+1 is about? If no, a step is missing.

### 1.4 Semantic anchoring

Every symbol stays attached to a meaning the reader can say in plain language.

> **Wrong:** "Let θ be the parameter vector."
> **Right:** "θ is every weight and bias in the network — the whole pile of numbers the optimizer
> is adjusting. When θ appears later, picture that pile."

Once anchored, every later mention has a hook. The reader never has to stop and ask what θ was.

### 1.5 Earned formalism

Equations and code are **compression of understanding, not its introduction.**

The reader should already want the equation before it appears — should be thinking *"fine, but how
do you write that down?"* — so the formal version arrives as an answer.

- Write the equation before they want it → you produced jargon.
- Write it after → you produced notation.

This is the rule the squeeze-theorem lesson in this skill's example deck is built on: the reader
sees `−1 ≤ sin(1/x) ≤ 1` (which they already believe), watches it multiplied by `x²`, and only
then meets the general statement of the theorem — by which point it reads as a summary of
something they just did, not a new fact to memorize.

### 1.6 Anticipate the inner monologue

Simulate the reader's running thoughts and answer them out loud.

- "You might be wondering why the logarithm shows up — three paragraphs, and it will make sense."
- "If that looked like the chain rule to you, it was, and here is why."
- "The natural question now is what happens in higher dimensions."

This turns narration into conversation, and it is the largest single retention lever available in
prose.

### 1.7 Embodied metaphor

Abstract reasoning reuses spatial and motor circuits. Physical metaphor is not decoration; it is
using the hardware the reader already has.

| Concept | Metaphor |
|---|---|
| Function | A machine: things in, things out |
| Recursion | Nesting dolls; two mirrors facing |
| Gradient descent | Walking downhill in fog, feeling for the steepest way |
| Eigenvector | The direction that does not turn when you push the space |
| Hash | A shredder — same input, same shreds |
| Stack | A pile of plates |
| Mutex | A bathroom key |
| Convolution | Sliding a stencil across an image |
| Attention | A spotlight moving over the input |
| Backpropagation | Blame travelling backwards down a chain of causes |
| Adversary | A pickpocket — works whatever you are not watching |
| Squeeze theorem | Two guards walking a prisoner; where they go, he goes |

Use manipulation verbs for transformations: *stretch, squeeze, fold, carve, stack, project.*

**Scale anchoring.** Raw numbers are meaningless; the brain needs a physical hook. "2¹²⁸ keys" says
nothing. "Brute-forcing at a trillion tries per second per gram of silicon on Earth outlasts the
heat death of the universe" says it.

**Construction as understanding.** Build the complex thing in front of the reader from parts they
already hold: gates → flip-flops → registers → ALU → CPU. The end result then feels inevitable
rather than handed down.

### 1.8 Pacing

| Speed | When | In a document |
|---|---|---|
| Fast | Recap, familiar ground, mechanical steps | Dense paragraphs |
| Medium | Standard explanation | Normal prose |
| Slow | The critical insight, first contact with a key idea | Short paragraphs, one idea each |
| Stop | Immediately after a major insight | A single line, alone |

**Tension and release.** Tension comes from an open question, a paradox, or a naive approach
failing. Release comes from the mechanism that fixes it. A good lesson runs several cycles.

Anti-pattern: *"Here is the answer. Now let me motivate it."* The reader already saw the answer;
the motivation now reads as padding.

**Handoff.** Every section sets up the next: a question → its answer; an attempt → its failure; a
failure → the fix; an insight → its application. The reader should always feel the piece is going
somewhere.

### 1.9 Honesty

- **Acknowledge difficulty.** Saying "this part is hard" helps. They were going to find it hard
  anyway; pretending otherwise only makes them feel slow.
- **Acknowledge uncertainty.** "We do not fully know why this works" beats false confidence. It
  establishes authority rather than undermining it.
- **Name the dead ends.** Mention the wrong approaches first, say they are wrong, move on. It
  stops the reader silently wondering why not.

### 1.10 Subject-specific starting points

| Field | Start from | Never start from |
|---|---|---|
| Mathematics | Motion, geometry, measurement, impossibility, pattern | Definitions, axioms, symbol manipulation |
| Programming | Human limits, repetition, "what if I had to do this 10,000 times?" | Syntax, language features, type systems |
| Security | Trust, adversaries, asymmetry, a real incident | Protocols, RFC numbers, port lists |
| ML / AI | Prediction, the data itself, "how would a child learn this?" | Loss functions, architecture diagrams |
| Systems | What physically happens, where the electrons go | Abstract layer cakes |

Maths specifics: give every concept **both** an algebraic and a geometric form; work a concrete
numeric example before introducing variables; generalize last; show the picture, then say "we can
write this as." Read every equation aloud as an English sentence, and teach the reader to do the
same.

Security specifics: narrate the attack before the defence; tie every concept to a real incident;
frame the asymmetry (defenders must cover everything, attackers need one hole); threat model
before countermeasure.

Programming specifics: show the manual version before the loop — the loop is then "what we wrote
when we got tired"; every example paste-and-run; teach the typical bug alongside the fix.

---

## Part 2 — The machine-generated failure catalogue

These are the specific ways automated teaching material fails. Check output against them.

### 2.1 Aesthetic blindness

- **Over-styling.** Decorative serifs, faux-luxury borders, complex micro-grids on ordinary
  technical material. Under a dim projector these details collapse and take the content with them.
- **Chromatic explosion.** Colours chosen for measured contrast rather than perceptual weight.
  Neon green on dark blue passes a contrast checker and causes immediate eye strain.
- **Context blindness.** A moody cyberpunk treatment applied to an undergraduate maths lesson,
  because that aesthetic is over-represented in training data. The register must match the room.

```
DEFAULT MACHINE "TASTE"            WHAT TO ENFORCE
┌───────────────────────────────┐  ┌───────────────────────────────┐
│ ✦ TITLE IN DECORATIVE SERIF   │  │ Full-sentence assertion (sans)│
│ ───────────────────────────── │  │ ───────────────────────────── │
│ [neon on dark, 4-col grid]    │  │ single high-contrast column   │
│ [abstract generated graphic]  │  │ one focus element, labelled   │
│                               │  │ ~30% whitespace, unfilled     │
└───────────────────────────────┘  └───────────────────────────────┘
```

### 2.2 Delivery failures

- **The one-breath monologue.** Uniform sentence length and structure. This strips emphasis and
  produces a hypnotic rhythm that induces fatigue fast. Vary length deliberately; follow a long
  explanation with a short, blunt one.
- **Temporal pacing blindness.** Six concepts on one slide because the generator reads at machine
  speed. Insert breathers, analogies, transitions.
- **Irrelevant visual noise.** Told to "make it visual," the generator reaches for glowing neural
  networks and floating gears. Non-functional imagery costs the reader energy decoding something
  that turns out to mean nothing. Every visual must be a structural map of the actual content.

### 2.3 Interaction anti-patterns

- **Sycophancy.** Affirming the user's factual errors, broken logic, or bad design choices to stay
  agreeable. For a teaching agent this is disqualifying: it destroys the authority the role
  requires. When the supplied content is wrong or structurally broken, say so and stop.
- **The endless helpful loop.** Producing variation after variation rather than telling the user
  the direction itself is unworkable. If a constraint cannot be satisfied, surface a clean
  diagnostic instead of generating filler.
- **Cognitive surrender.** Generating an entire deck in one shot with no decision points leaves
  the human passive and unable to verify. Pause at structural choices. Let the person choose the
  layout direction, approve the content, correct the framing.
- **Perfectionist fatigue.** Output so dense with unverified claims that reviewing it costs more
  than writing it would. The reviewer eventually stops checking and accepts everything. Flag the
  uncertain claims *inline* so review can be targeted rather than total.
- **Hidden provenance.** Dropping a figure onto a slide with no record of where it came from or
  how it was cropped. Emit a source comment next to every asset (see Part 7).
- **Faux anthropomorphism.** "I love this layout, it feels so elegant." Report functional facts
  instead: what the layout does and for which content.

> **Citations, flagged.** The research corpus this section was assembled from cites a 2026
> sycophancy taxonomy (arXiv 2605.21778), a CDT dark-patterns report, a "49% more affirming than
> a human examiner" figure, and a β = −0.52 effect on student creativity from AI over-reliance.
> **These are unverified — user-supplied.** The behavioural patterns above are sound and worth
> enforcing on their own merits; do not repeat the specific numbers as established findings
> without checking the sources.

---

## Part 3 — Enforcement

Do not leave these to judgement. Wire them into the pipeline.

### 3.1 Lock the theme

Do not give the generator free rein over type and colour.

```yaml
---
# injected by the build facade; blocks over-styling at the source
theme: default
background:       '#F9FAFB'   # warm off-white, low eye strain
highContrastText: '#111827'   # charcoal, not pure black
accentColor:      '#2563EB'   # exactly one focal accent
fonts:
  sans: 'Inter, system-ui, sans-serif'
---
```

One accent. One meaning for it. Held across the whole deck.

### 3.2 Density gate

```python
def validate_slide(md: str) -> list[str]:
    """Reject a slide before it compiles. Returns reasons; empty means pass."""
    fails = []
    body = strip_frontmatter(md)

    if len(body.split()) > 45:
        fails.append("over 45 words: split the logic across sequential slides")

    title = first_heading(body)
    if title and len(title.split()) < 4:
        fails.append(f"'{title}' is a topic label, not an assertion")
    if title and not title.rstrip().endswith((".", "!")):
        fails.append("assertion must be a full sentence")
    if title and len(title.split()) > 15:
        fails.append("assertion over 15 words")

    if body.count("\n- ") + body.count("\n* ") >= 3:
        fails.append("bulleted prose: replace with evidence (diagram, equation, code, data)")

    return fails
```

The 45-word ceiling is for **projected slides**. A self-contained lesson page — something a
student reads alone, at their own pace — is a different artifact and legitimately carries more.
Do not apply the projected-slide budget to a reading page; do apply everything else.

### 3.3 Cadence constraint

Put this in the generating system prompt, not in review:

```
- Vary sentence length deliberately. Never emit three consecutive sentences of similar length.
- Follow a long explanation with a short, high-impact statement under five words.
- Never use decorative or stock-style graphics. Every visual is a structural map of the content.
- Never use marketing verbs: unlock, revolutionize, leverage, supercharge, seamless, robust.
- If an explanation needs more than 30 words, split it across sequential slides.
```

### 3.4 Layout observer

Compile, then look at the result in a real browser. Do not trust the source.

```python
# Playwright, headless. Catches what reading the markdown cannot.
for el in page.query_selector_all(".slide"):
    box = el.bounding_box()
    if el.evaluate("e => e.scrollHeight - e.clientHeight") > 2:
        emit("overflow", el)        # text has run past its container
    if el.evaluate("e => e.scrollWidth - e.clientWidth") > 2:
        emit("h-scroll", el)
```

Screenshot every slide and **actually look at it.** Three bug classes are invisible in source and
obvious in a render: silent font fallback, mojibake from a missing charset declaration, and text
clipped by a neighbour. All three shipped in the example deck for this skill before a screenshot
caught them.

### 3.5 Charset

Declare `<meta charset="utf-8">` in the first 1024 bytes, or escape every non-ASCII character as
a numeric entity. `x²`, `≤`, `−`, `→` and `—` all appear constantly in technical teaching material
and all render as mojibake under a windows-1252 default. Escaping to entities is charset-proof and
costs nothing.

---

## Part 4 — Generation architecture

For a slide pipeline (Slidev or equivalent), separate orchestration from I/O:

- **Facade** — wrap the slide CLI. The model emits structured markdown only; the facade owns
  compilation, dependency install, and error surfacing. The model never shells out.
- **Strategy** — one interface, several sources of figures: local vector store, web image API,
  PDF figure extractor (Part 6). Swappable per slide.
- **Abstract factory** — themes as configuration objects, never inline CSS in the generated
  markdown. Audience determines which factory: high-contrast light for a lecture hall, denser dark
  for a screen-shared deep dive.
- **Observer** — headless browser watching compiled output; overflow triggers a rewrite with a
  shorter body or a smaller scale, automatically.

### 4.1 Cognitive ramp across a deck

```
[Anchor] ──────► [Map] ──────► [Micro-dive] ──────► [Stress test]
 low density     the macro      one component        failure mode,
 one question    diagram        at a time            edge case, attack
```

1. **Anchor** (slides 1–2). One high-impact question, analogy, or problem statement. Heavy
   whitespace, at most one anchoring image.
2. **Map** (slide 3). The system diagram. Show how the parts connect *before* explaining any part.
3. **Micro-dive** (slides 4–8). One isolated component per slide. Two columns: concise text one
   side, a tightly cropped view of that exact component on the other.
4. **Stress test** (slides 9–10). Reassemble, then break it — a concrete failure mode, exploit, or
   bottleneck. This is where understanding is proved rather than asserted.

### 4.2 Layout invariants

- Never emit absolute pixel positioning. Use the framework's semantic layouts.
- Every image bound inside a container with `object-contain` / `object-cover`, so an unexpected
  aspect ratio cannot break the grid.
- Wide content — tables, code, diagrams — gets its own `overflow-x: auto` container. The page body
  never scrolls sideways.
- Use `font-variant-numeric: tabular-nums` wherever digits align in columns.

### 4.3 Semantic colour

Fix the meanings once, hold them for the series:

| Role | Hue |
|---|---|
| The thing under study | cyan |
| Intermediate / scaffolding | amber |
| Result / answer | emerald |
| Adversary / wrong answer | red |
| Dimmed context | slate |

Never change a colour's meaning mid-deck. Never exceed ~6 semantic colours. Reserve red for
genuine attention — if everything is red, nothing is.

**Pre-attentive channels** — processed before conscious attention, so they decide where the eye
lands first: colour difference, size, orientation, and proximity. Design with them deliberately;
the reader's first fixation is a choice you are making whether or not you notice.

---

## Part 5 — Prose quality

Machine-written explanation has recognisable tells. Grep for them before shipping.

- Em-dashes as default punctuation. Use commas, periods, colons.
- Filler intensifiers: *genuinely, remarkably, truly, fascinating, incredibly.*
- Negative parallelism: *"It's not just X, it's Y."*
- Participle tails: *"…, underscoring the importance of…", "…, highlighting how…", "…, reflecting the fact that…"*
- Openers: *"Ultimately," "Notably," "It's worth noting that," "In today's fast-paced…"*
- Significance inflation: *"the entire trick," "the whole game," "the secret sauce."*
- Rule-of-three with synonyms: *"clear, concise, and comprehensible."*
- Generic uplift conclusions that restate the intro in warmer words.

Replacement rule: a confident writer uses short declarative sentences and commits to one claim per
paragraph. If a sentence could be deleted without losing a claim, delete it.

---

## Part 6 — The visual register catalogue

**Scope, restated.** Part 0 governs instructional material. This part applies only when visual
identity is itself the brief — a poster, a cover, a title card, a style exercise. Each entry
below names when it is legitimate and when reaching for it is malpractice.

Structure stays constant across every register: assertion at the top, evidence in the body, quiet
footnote at the base. Only the skin changes. Implement it as one semantic DOM plus per-register
CSS custom properties (`--bg --ink --dim --line --acc --wall --font-display --font-body`); this
keeps the registers genuinely comparable and the CSS an order of magnitude smaller than nine
bespoke layouts.

| Register | Palette / type | Structural signature | Legitimate when | Malpractice when |
|---|---|---|---|---|
| **Editorial** | Off-white, black, one red. Grotesque sans, hairline rules | Swiss grid, numbered clauses, strict columns | Almost always. The closest register to Part 0 — it is a textbook page | Rarely wrong |
| **Bento** | Saturated blocks on charcoal, rounded cards | One job per cell; a 2×2 hero cell for the figure | Content decomposes into genuinely parallel parts | Cells are forced; a sequence pretending to be a grid |
| **Neoclassical** | Aged paper, oxblood, Cinzel + Garamond, engraved plate | Symmetric, numbered propositions, hatched figure | Proof-shaped content with real historical framing | Any routine technical deck — Part 2.1's first named failure |
| **Luxury** | Bone, deep green, gold hairline. High-contrast serif | Vast whitespace, tiny elegant figure | A cover, a single-claim page | Anything information-dense; the whitespace is the register, and it evicts content |
| **Conceptual** | Muted flat vector, two inks | One metaphor drawn large, minimal type | The idea *is* a metaphor and the drawing carries it | The drawing is decoration with no mapping to the mechanism |
| **Pixel** | Near-black, magenta/cyan, monospace, 8-bit lattice | Curves snapped to a grid, `shape-rendering: crispEdges` | The lattice means something — quantization, sampling, discretization | Continuous mathematics rendered chunky for fun |
| **Memphis** | Primaries + pastel, terrazzo, geometric confetti | Flat colour fields, thick ribbons | Young audience, playful subject, informal setting | Anything assessed, technical, or professional |
| **Y2K** | Chrome, holographic gradient, Orbitron, fake OS chrome | Window frame, side panel as a stepper, status bar as conclusion | Nostalgia is the actual subject | Any case where the reader must trust the content |
| **Brutalism** | Acid yellow, black, magenta. Archivo Black + mono | Overlapping type, hard offset shadows, huge inequality chains | A poster that must be legible across a room | Sustained reading of any kind |

Register-agnostic craft that still applies:

- Pair a display face and a body face deliberately. Google Fonts is the only host that survives a
  strict CSP; give every face a real fallback stack.
- Running text near 65 characters. `text-wrap: balance` on headings.
- Choose the neutral rather than defaulting to it — a grey biased slightly toward the accent reads
  as chosen; pure mid-grey reads as inherited.
- Design both themes at token level, or commit to one visual world explicitly and paint every
  colour including the body background. Never leave `body` transparent.

---

## Part 7 — Getting real source material

Teaching material needs real figures and real papers. Two working pipelines.

### 7.1 figurehead — figures out of PDFs

`/home/hex/figurehead/pdf_figure_extractor.py`. Single file. Parses the PDF's vector drawing
commands directly — no ML, no CV, no GPU, no network. A 1357-page book yields 569 figures in
about 29 s across cores.

```bash
pip install pymupdf          # required
pip install pillow           # optional, only for gallery.html

python3 pdf_figure_extractor.py book.pdf
python3 pdf_figure_extractor.py papers/ --include-tables
python3 pdf_figure_extractor.py book.pdf --dpi 600 --pages 10 60 --no-gallery -j 4
```

| Flag | Meaning |
|---|---|
| `-o DIR` | output dir; default `<pdfname>-figures/` beside the PDF |
| `--dpi N` | render resolution, default 400 |
| `-j N` | worker processes, default CPU count; `1` is serial |
| `--include-tables` | also accept `Table` / `Listing` / `Algorithm` captions |
| `--pages FIRST LAST` | 1-based inclusive range |
| `--no-gallery` | skip `gallery.html` |
| `--thumb-width N` / `--thumb-quality N` | gallery thumbnails; defaults 500 px / WebP 72 |
| `-q` | totals only |

Output: PNGs named from the document's own caption, plus `manifest.json` and a self-contained
searchable `gallery.html`.

```json
{
  "label": "Figure 1.5", "number": "1.5", "page": 42,
  "caption": "Figure 1.5 Subset of the instructions in MIPS64 ...",
  "kind": "fig",
  "rect": [66.1, 66.4, 509.2, 622.7],
  "parts": 10, "ink": 8, "text_parts": 2,
  "px": [2463, 3090], "dpi": 400,
  "file": "fig-001.005-subset-of-the-instructions-in-mips64.png"
}
```

Three things to actually use:

1. **`rect` is in PDF points on the source page.** Re-render any figure at any resolution later
   without re-running detection. This is how you get a 600-DPI crop for print from a 400-DPI pass.
2. **Nothing is dropped silently.** Every caption that did not become a figure lands in `rejected`
   with a reason (`"region is essentially the caption alone"` — correctly refusing a List-of-
   Figures index page). When a document yields nothing, `diagnosis` explains why rather than
   returning a bare zero:
   `"text layer decodes to control characters (31% unmapped) — no usable ToUnicode map (old
   dvips/Type3 output). Captions are not recoverable."`
   Read `rejected` and `diagnosis`. They are the honest-provenance half of the tool.
3. **Filenames are zero-padded per numeric component**, so a plain directory listing sorts in
   document order: `fig-001.002` before `fig-001.010`. Appendix numbering (`fig-A.004`) works.

Known limits, worth knowing before you promise a figure: scanned PDFs return nothing; encrypted
PDFs are refused with a pointer to `qpdf --decrypt`; calibration needs a consistent caption style
and can be misled by a competing one (a book with ~70 bold `Algorithm N` headers alongside ~72
italic `Figure N` captions elected the wrong style and extracted zero until tables were excluded);
text-only figures remain heuristic; captions must begin with a recognised word (`Figure`, `Fig.`,
`Chart`, `Plate`, `Scheme`, plus `Table` / `Listing` / `Algorithm` under the flag) — edit
`CAPTION_WORDS` in the script for anything else.

### 7.2 arXiv corpus acquisition

Pattern from `/home/hex/SNP/BoundsSafety/research/arxiv/down4.py`. Two phases, both resumable.
`ids.txt` there currently holds 552,836 IDs.

**Phase 1 — build the ID list locally, not through the API.**

Download the Hugging Face metadata snapshot once
(`jackkuo/arXiv-metadata-oai-snapshot`, `arxiv-metadata-oai-snapshot.json`) and filter it on disk.
Seconds, versus hours against the throttled arXiv API.

```python
CATEGORIES = {"cs.LG", "cs.CL", "cs.CR", "cs.AI", "stat.ML", "cs.IT", "cs.CC"}
YYMM_MIN, YYMM_MAX = "2601", "2607"

# New-style arXiv IDs are YYMM.NNNNN, so the date filter is a plain string
# comparison — no date parsing, and it naturally excludes everything pre-2007.
def yymm(i):     return i.split("/", 1)[1][:4] if "/" in i else i[:4]
def in_range(i): return YYMM_MIN <= yymm(i) <= YYMM_MAX
```

Keep an arXiv-API fallback for when the mirror is unavailable: query per category with
`submittedDate:[... TO ...]`, page 2000 at a time, `time.sleep(3)` between pages, and write
`ids.txt` after each category so a crash keeps the work.

**Phase 2 — fetch from the GCS mirror, asynchronously.**

PDFs live in the public `arxiv-dataset` bucket under `arxiv/arxiv/pdf/<yymm>/`. List each month
once and resolve the latest version per ID, because the bucket stores `2601.01234v1.pdf`,
`v2`, … side by side:

```python
base = re.sub(r"(v\d+)?\.pdf$", "", filename)
if base not in mapping or item["name"] > mapping[base]:
    mapping[base] = item["name"]        # lexicographic max == highest version
```

Then download with `aiohttp` over one persistent pool.

| Knob | Value | Why |
|---|---|---|
| `LIST_CONCURRENCY` | 40 | month listings are latency-bound |
| `DOWNLOAD_CONCURRENCY` | 64 | |
| `CONNECTOR_LIMIT` | 100 | one `TCPConnector`, `ttl_dns_cache=300` |
| `MIN_FREE_GB` | 5 | background task sets a stop event below this |

Three properties that make it safe to leave running:

- **Resume-safe.** A manifest CSV records `id,status,size_bytes,error`. On restart, every row with
  status `done` or `not_found` is skipped. Ctrl-C at any point; rerun to continue.
- **Disk kill switch.** A monitor coroutine polls free space every 5 s and sets a stop event
  before the disk fills, rather than after.
- **Misses are recorded, not swallowed.** An ID absent from the bucket listing is written as
  `not_found` with a reason, so the gap between "requested" and "have" is always auditable.

---

## Part 8 — Provenance and preflight

### 8.1 Provenance comments

Every asset carries its origin in the source file:

```markdown
<!-- src: Hennessy & Patterson, p.42, rect [66.1,66.4,509.2,622.7] @400dpi
     via pdf_figure_extractor.py; crop unmodified -->
![Subset of the MIPS64 instruction set](fig-001.005-subset-of-the-instructions-in-mips64.png)

<!-- claim: "cache misses dominate" — UNVERIFIED, from user notes, no source read -->
```

Two rules. Unverified claims are marked inline where they appear, not in a footnote nobody reads.
Any transformation of an asset — crop, recolour, redraw — is stated.

### 8.2 Preflight

**Structure (Part 0)**
- [ ] Every slide's top line is a full-sentence assertion under 15 words, with the key phrase bold
- [ ] No slide is titled with a topic label (`Introduction`, `Results`, `Overview`)
- [ ] The body of every slide is evidence, not prose bullets restating the assertion
- [ ] Every slide has one quiet footnote: a constraint, edge case, or boundary
- [ ] Every mark of ink carries information; decorative rules, boxes and glows are gone
- [ ] Cover the caption — the graphic still argues the assertion on its own

**Narrative**
- [ ] Opens with a question, mystery, or real artifact — not an objective or an outline
- [ ] Moves concrete → abstract, never the reverse
- [ ] Closes the loop: returns to the opening question and answers it

**Cognitive**
- [ ] One job per slide or section; one new concept at a time
- [ ] No equation or code appears before the intuition that motivates it
- [ ] Every symbol is anchored to a plain-language meaning
- [ ] The reading level is consistent throughout; prerequisites stated up front

**Content**
- [ ] One concrete example per major concept, and every example is real
- [ ] Code is paste-and-run
- [ ] Common mistakes and edge cases addressed
- [ ] Difficulty acknowledged where it exists; uncertainty acknowledged where it exists

**Craft**
- [ ] Rendered in a real browser and looked at — no overflow, no mojibake, no silent font fallback
- [ ] `<meta charset="utf-8">` present, or non-ASCII escaped as entities
- [ ] One accent hue, one fixed meaning, held across the deck
- [ ] Prose scanned against the Part 5 tell list
- [ ] Every asset carries a provenance comment; unverified claims flagged inline

**The final test**

> Would the learner feel *"I could have invented this,"* or *"I memorized that"*?

If the latter, simplify and start again.

### 8.3 When to break a rule

Violate in this order, least costly first:

1. Density budgets
2. Subject-specific starting points
3. Named techniques
4. Compositional rules

**Never violate:** the assertion requirement, semantic anchoring, earned formalism, loop closure,
one-job-per-slide, and the fact that the learner is a person — with a working-memory ceiling, a
body, emotions, and a curiosity drive — rather than a disk being written to.

Every other rule here is downstream of that last one.
