# Pillar 4, the templates

The goal in one line: even the weakest model, told only to pick a template and fill its
slots, makes a slide that teaches and reads as human, because the template is the teaching
move and the slots are the teaching, so a filled slide cannot come out empty, ugly, or off
the point.

This folder holds the design patterns. Each of the 27 files in `templates/` is one teaching
move in visual form. A file has two parts, a rule header that says when to use it and what it
must carry, and the template code with clearly marked slots the model fills. The stylesheet
`templates/_contract.css` defines every class the templates use. A worked, filled deck is in
`examples/`.

The model never designs a slide. It picks a template from this set, picks a real figure from
the ranked variants pillar 2 hands it, and fills the text slots, which are the manuscript's
teaching fields. Nothing it picks can make a slide empty or ugly, because the fullness gate
will not render one that is.

## How this sits inside Slidi

Structure generates behavior. The old decks were empty because emptiness was possible. Here
it is not. The manuscript already teaches, held to the eighty principles by the gate. A slide
is cut from an idea in the manuscript, and the cut is a template whose slots are that idea's
fields. So the intelligence lives in three deterministic places, the manuscript, the template
set, and the gate, and the model only triggers and picks.

These templates fill the contract in the project design bible, the `slidev-ultimate` skill.
The base classes, `.fig-row`, `.fig-note`, `.fig-full`, `.ann`, `.refs`, `.hl`, the table
style, and the `<Kt>` math component, come from that bible, Part 13.1 and Part 6.2. In a real
build those live in `framework/styles/index.css` and `framework/components/Kt.vue`.
`templates/_contract.css` restates them, so a filled template renders on its own for review,
and adds the small set of template-specific classes. The values are kept identical. Do not
fork them.

## The register: Slidi builds lectures, not conference talks

The design bible bans a few slide kinds outright, the section divider, the standalone
question, the agenda, the thank-you. Those bans are written for a timed conference talk, where
every slide the chair is timing must carry measured evidence. Slidi builds educational decks,
which is the lecture register, and the bible itself says so in Part 16.4: in a lecture,
scaffolding stays on, pauses are content, retrieval matters more than coverage, and one idea
per slide raises the slide count on purpose.

The rubric requires the very moves the conference register bans. Principle 10 requires the
deck to open with a map. Principle 68 allows a question when its answer is the next thing.
Principle 58 requires each section to close by naming the gain. Principle 74 requires the
structure to be visible. So Slidi keeps the map, the check-question, the section marker, and
the recap, and builds each one to carry real content. The map carries the real placement, not
a table of contents. The section marker carries the part's claim and its promised gain, not
four words on a dark canvas. The check-question gives its answer on the same slide, never a
question hanging alone. This is the bible's deeper rule kept, evidence with a claim, while the
lecture moves the rubric needs are provided. Every template says which side of this it sits on
in its header.

## Figure and diagram rules

A figure is an argument made visible. It is not decoration, and it is not a word in a box.
These rules decide when a figure earns its place and how it has to be drawn.

**Real artifacts only (principle 27).** Every figure slot resolves to a real source in the
ledger. Pillar 2 downloads, extracts, describes, and ranks real figures, and the model picks
from that set. No template ever asks the model to invent a diagram. A figure path that does
not resolve in the ledger fails the gate.

**Load bearing, not decoration (principles 28, 67).** A figure is load bearing when covering
the headline still leaves the figure making the argument. If the figure only illustrates the
headline, it is decoration, and it is cut. Every figure slot in a template is bound to the
idea's `supports_claim`, so the figure must do the work named there. The claim and the figure
that shows it share the slide, so belief is immediate.

**Lettering legible from the back (principle, and bible Part 5.4).** The canvas is 980 by 552
pixels, one pixel to one projector point, so the 17 pixel body is a 17 point body and reads
from a metre back. Any lettering inside a figure must be at least the size of the slide body
text, and ideally larger. A figure whose internal labels are smaller than the body text is
illegible at slide scale and must be cropped to the part that matters or replotted. Crop
rather than shrink, because a cropped region at full size beats a whole figure at a third.

**Annotation on the figure, not in a caption (principles 5, 69, and bible Part 6.5).** The
part of the figure the claim is about is labelled on the figure, added at extraction time,
with a short callout. The plain reading sits beside the figure in the note column. The label
sits by the thing it labels, so the eye does not shuttle to a paragraph and back. Guttag draws
red arrows straight onto the code line under discussion. twada labels the two nodes of a
causal loop and adds a one line legend saying what the open-circle arrowhead means. That
legend is principle 53, explain the notation choice, done on the figure.

**Cite where the reader stands (principles 29, 30).** Every slide carrying a sourced figure or
number has a `.refs` strip pinned to the bottom margin, tiny, in the running sans face,
naming the source and the figure or page number. The attribution is where the doubt occurs,
not filed at the back. A figure number is what lets someone find it, so omitting it turns a
citation into a gesture.

**One figure, one focal point.** The eye lands on the claim, then the figure, then the note.
Two figures on a slide only when they are meant to be compared, and then they are numbered in
the refs strip. The figure yields if space is tight, the text never does, because a shrunk
figure is still readable and clipped text is not.

**Draw only when the search returns nothing (bible Part 1.1).** The order of preference is the
figure from the paper that establishes the claim, then the textbook figure that teaches it,
then a measured plot from real data, and only last a schematic drawn for the deck, and only
for the deck's own system. A hand-drawn version of a figure that already exists is less
accurate, uncited, and slower, and it teaches a made-up understanding.

## Direct patterns

The explicit layouts, each one a template. Every one was seen in a real deck, listed under the
evidence below.

- Figure left, text right, and its mirror. The workhorse. Templates 05, 06.
- Full-bleed annotated figure, one sentence saying what to look at. Template 07.
- Two-figure or two-panel compare, observation against interpretation, before against after.
  Template 08.
- Worked build, numbered steps done in the open. Template 09.
- Check shown, a command and the output that confirms it. Template 10.
- Equation with each term named in plain words beside it. Template 11.
- Short derivation carried through in full, aligned. Template 12.
- Big number, one concrete value then what it means. Template 14.
- Data table read down a column. Template 15.
- Code with the key line annotated on the code. Template 16.
- Quote from a source with the source shown and explained. Template 22.
- Section marker with the part number, claim, and gain. Template 21.
- Map or placement that narrows to the topic. Template 02.
- Recap of the sentences worth keeping. Template 20.
- Title, define-term, mistake-and-fix, caveat, intuition-then-mechanism, check-question,
  shape-before-value, section-gain, closing, timeline. Templates 01, 23, 17, 18, 13, 19, 24,
  25, 26, 27.

## Indirect patterns, and what makes a slide read as human

These are not layouts. They are the quiet rules that separate a considered deck from a machine
one, and they are the ones a weak model would get wrong if the template did not hold them.

**Density varies with content.** Guttag leaves half a canvas open on a small idea and packs a
code slide tight. The map slide breathes, the table slide is dense. A machine deck fills every
slide to the same level, and that evenness is the tell. The templates carry different amounts
by design, so density follows the idea, not a fixed shape.

**The title-to-body type ratio is large and steady.** Guttag sets the title near twice the
body size. The keynote decks push a statement to forty or sixty points with almost no body.
Within a register the ratio holds slide to slide, so the reader learns it once. The templates
fix the ratio in the stylesheet.

**The eye lands on the claim first.** The headline is a claim that could be false, set at the
top, then the single figure, then the note. One focal point per slide. A headline that is a
topic label, Introduction, Background, Results, is banned, because the reader cannot disagree
with it.

**One accent color, load bearing.** Guttag uses red for one thing at a time, the new term, the
current focus, the checkpoint. twada maps a color to a concept and holds it across the whole
deck, green for quality, yellow for speed, so color becomes notation. The templates allow one
highlight per slide, `.hl`, on the term the sentence turns on. Two highlights and neither
lands.

**Consistent furniture.** The same title style, the same bullet marks, the same source strip on
every slide. Guttag keeps one footer and one bullet system throughout. Consistency lowers the
cost of reading, which is principle 35 and 59. The templates share one stylesheet, so the
furniture cannot drift.

**Concrete before symbolic, across slides.** Guttag shows a real backpack and real objects, and
a real menu with real calorie numbers, before the sum with V and W and before the greedy code.
The order embodies principles 2 and 3. The templates are ordered analogy, plain, worked,
figure, formal, so the concrete always leads.

**A person is present.** This is the hardest thing and the one a machine misses. Guttag titles
a slide My Least-favorite Knapsack Problem, and asks Are We Just Being Stupid before answering
Alas, no. twada uses a bomb-defusing still to stand for a risky release. atty303 sets a
thinking-face aside with a first-person guess about the future. These carry voice, humor, an
opinion, a cost someone paid. A deck with none of that is correct and dead. The templates keep
a narration slot for the presenter voice, and the mistake-and-fix, caveat, and intuition
templates exist so the deck can admit a wrong turn, a limit, and a first confusion, which is
where the human shows. The manuscript's `narration`, `caveats`, and hard-idea fields feed
these, so the voice comes from the writer, not from decoration.

**Sources are real and shown.** Every Guttag image carries a fair-use source line. twada prints
the source URL and the book cover and the page numbers. The templates put a `.refs` strip on
every sourced slide, so sourcing is per slide and effortless to follow.

## The emptiness contract

The task the templates solve is that a slide cannot render half empty. Each template states a
minimum-fill contract in its header, listing the required slots and what the gate rejects.
Three rules run across all of them.

1. **A claim, always.** Every template requires a headline, and the headline must be a
   sentence that could be false, not a topic label. Writing it is stating the teaching point.

2. **Evidence, always.** Every content template requires its evidence slot filled, a figure, a
   table, an equation, code, a worked step, a number, or a quote. The slots are shaped so
   filling them is the same act as teaching. You cannot fill the figure-left template without
   saying what the figure shows and what follows from it. You cannot fill the equation
   template without naming each term in plain words. You cannot fill the check-question
   template without giving the answer.

3. **Optional slots drop, they do not blank.** A worked build with three steps drops steps
   four and five rather than rendering empty badges. A recap with two lines drops the rest.
   The fullness gate reads the required slots, and a missing one sends the slide back to be
   re-planned, not shipped.

This is how a weak model is enough. It cannot leave a slide empty, because the template will
not let a required slot be blank, and the gate will not render one that is.

## The 27 templates, mapped to teaching moves and principles

Each row is a template, the teaching move it carries, the principle ids from
`rubric/eighty-principles.yaml` it serves, and the manuscript field or fields whose content
fills it.

| # | Template | Teaching move | Principles | Fills from |
|---|---|---|---|---|
| 01 | title | place the topic, set the voice | 10, 75, 12, 18, 35 | subject, spine, presenter |
| 02 | map | place the topic in the world, then narrow | 10, 11, 72, 34 | deck.map |
| 03 | analogy | begin from what the reader owns | 1, 2, 69, 55 | idea.analogy |
| 04 | meaning-first | say what it means before any machinery | 4, 6, 16, 75 | idea.plain |
| 05 | figure-left | claim, with the figure that proves it beside | 28, 67, 27, 29, 55 | idea.figure, idea.plain |
| 06 | figure-right | the mirror, for rhythm and text-then-picture | 28, 67, 27, 29 | idea.figure, idea.plain |
| 07 | figure-full | the figure is the whole argument | 28, 67, 27, 70 | idea.figure |
| 08 | compare | scan one thing against another | 47, 64, 62, 24 | two ideas, or observation vs reading |
| 09 | worked-step | work the result in the open, step by step | 7, 44, 8, 76 | idea.worked_example.body |
| 10 | check-visible | show the verification as teaching | 45, 7, 76, 47 | idea.worked_example.check |
| 11 | equation-callouts | formal, only after naming each part | 4, 5, 53, 2 | idea.formal |
| 12 | derivation | carry a short derivation through in full | 8, 7, 9, 42 | idea.worked_example, idea.formal |
| 13 | intuition-then-mechanism | teach a hard idea twice | 24, 25, 26, 55 | idea.analogy, idea.mechanism |
| 14 | big-number | one concrete number, then its meaning | 43, 2, 63, 21 | idea.worked_example, idea.plain |
| 15 | data-table | a comparison read down a column | 67, 47, 52, 63 | idea.worked_example |
| 16 | code-trace | real code, the key line annotated | 7, 45, 76, 44, 5 | idea.worked_example.body |
| 17 | mistake-and-fix | a wrong turn and its fix | 46, 66, 19, 65 | idea.narration, idea.caveats |
| 18 | caveat | a limit stated plainly | 20, 65, 47, 36 | idea.caveats |
| 19 | check-question | a question, answered as the next thing | 68, 32, 40, 60 | idea.worked_example, idea.keep_sentence |
| 20 | recap | restate the sentences worth keeping | 32, 42, 75, 51 | idea.keep_sentence across ideas |
| 21 | section | mark a part, promise its gain | 74, 34, 58, 51 | section claim, idea.gain |
| 22 | quote | a source passage, shown and explained | 73, 29, 30, 22 | deck.sources, idea prose |
| 23 | define-term | define a term at first use | 31, 5, 60, 71 | idea.new_terms, idea.plain |
| 24 | shape-before-value | the shape of a result before the number | 64, 69, 43, 70 | idea.worked_example |
| 25 | section-gain | name what the reader can now do | 58, 39, 40, 79 | idea.gain across ideas |
| 26 | closing | what was achieved, and what still limits it | 78, 39, 40, 80 | deck.spine, deck.map |
| 27 | timeline | history as a chain of cause and effect | 22, 23, 33, 77 | idea prose, deck.sources |

The teaching order for an idea, principle 3, is analogy, plain, worked example, figure,
formal. Read down the templates that fill from one idea and that order is there: 03 analogy,
04 meaning-first, 09 or 16 worked, 05 or 07 figure, 11 formal. A hard idea, principle 24, adds
13. A new term adds 23. The deck-level moves, 01, 02, 21, 25, 26, come from the deck fields and
frame the ideas.

## Research evidence, with URLs

Every deck below was downloaded and rendered to images and read, so the patterns are drawn
from slides genuinely seen, not from memory. The render was done with pdftoppm and viewed as
montages of the pages.

**MIT 6.0002, Introduction to Computational Thinking and Data Science, Lecture 1, John Guttag,
Fall 2016.** The academic lecture register. Viewed slides 1 to 24: the white title with the
large left-set title and grey author line, the placement of computation before the specifics,
the figure-as-argument knapsack slides with the fair-use source line, the equation slide with
plain words framing the sum, the numbered brute-force algorithm, the power-set big number at
full length, the rhetorical check Are We Just Being Stupid answered on the next line, the menu
data table, and the greedy code with red arrows drawn onto the line under discussion. Source
of templates 01, 02, 05, 07, 08, 09, 11, 14, 15, 16, 17, 19.
- Slides PDF: https://ocw.mit.edu/courses/6-0002-introduction-to-computational-thinking-and-data-science-fall-2016/0a353b26f1c6bd161b28b3f249aa05d1_MIT6_0002F16_lec1.pdf
- Course slides index: https://ocw.mit.edu/courses/6-0002-introduction-to-computational-thinking-and-data-science-fall-2016/pages/lecture-slides-and-files/
- Companion course 6.0001 slides index: https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/pages/lecture-slides-code/
- MIT 6.006 lecture notes index, browsed: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/pages/lecture-notes/
- MIT 6.046J lecture notes index, browsed: https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/pages/lecture-notes/

**Takuto Wada (t_wada), Quality and Speed, 2020 Spring Edition, Developers Summit 2020.** The
high-contrast keynote register, a canonical example of effective technical talk slides. Viewed
the title with a color mapped to each concept and held across the deck, the big-question pivot
on its own colored canvas, the parallel term-and-gloss list, the full-bleed anime still used
as a metaphor with a bold caption bar, the quote slide with the book cover and page numbers
and the source explained, and the typographic causal loop with a one line legend explaining
its arrowhead. Source of templates 08, 13, 22, 24, and the color-as-notation finding.
- Page: https://speakerdeck.com/twada/quality-and-speed-2020-spring-edition
- Slides PDF: https://files.speakerdeck.com/presentations/2de4c404a69b4bcf97650a00c66b748f/quality-and-speed-devsumi-2020-edition.pdf

**AGAWA Koji (atty303), Software Architecture in an AI-Driven World, CyberAgent, 2025.** The
modern content register. Viewed the branded title, the section dividers with a giant part
number and the part name, the red one-line claim set under a black title, the clean bordered
tables, the monospace codebase-size data reveal, the nested term-and-gloss bullets, and the
light grey presenter-aside boxes carrying a first-person remark. Source of templates 21, 23,
and the presenter-aside human-voice finding.
- Page: https://speakerdeck.com/atty303/software-architecture-in-an-ai-driven-world
- Slides PDF: https://files.speakerdeck.com/presentations/fbafff7033fc48398fa2c79595ae319d/Software_Architecture_in_an_AI-Driven_World.pdf

**Supporting reading, consulted for the design rules.**
- speaking.io, Zach Holman on slide design. Section topics read: typography, images,
  dimensions, color. The page body did not return in full, so only the topic structure was
  taken. https://speaking.io
- Speaker Deck, most viewed 2025 roundup, used to find the popular technical decks above.
  https://blog.speakerdeck.com/2025s-most-viewed-speaker-deck-presentations/
- The project design bible, the `slidev-ultimate` skill, which states the canvas contract, the
  fit discipline, the figure sourcing order, the math-in-a-component rule, the table style, and
  the machine-register bans. It rests on named work. Alley, The Craft of Scientific
  Presentations. Garner, Alley and Wolfe 2012, on visual evidence on slides. The MIT NSE
  Communication Lab Slide Design CommKit. Doumont, Trees, Maps, and Theorems. Tufte on
  data-ink. Cowan 2001 on the working-memory limit. The expertise-reversal work of Sweller and
  colleagues, on why scaffolding helps a novice and hurts an expert.

## A note on the prose gate

The prose gate, `slidi/gate/prose_checker.py`, checks prose. It runs over the filled prose of
a slide, the manuscript fields that land in the slots, not over template scaffolding. A
template file carries HTML comment delimiters for its rule header and its speaker-note block,
and those delimiters use two hyphens, which the gate reads as an em dash when pointed at raw
template source. That is the gate scanning syntax, not writing. The prose in these files, the
rule headers and the example slides, carries no em dashes and no semicolons, and the filled
example passes the gate on its field text. Run the gate over a filled slide's fields, the way
the editor pass does, not over a template file whole.

## Files in this pillar

- `RULES.md`, this file.
- `templates/_contract.css`, the layout contract every template fills.
- `templates/NN-name.md`, the 27 templates, one teaching move each.
- `examples/git-snapshots-module.md`, eight templates filled from the git manuscript, to show
  what a filled slide looks like and that filling slots is the same act as teaching.

---

## Consecutive repetition

A template is not one-shot. The same one can run several slides back to back when the
teaching is one evolving object. The machine-readable rules are in `repetition.yaml`, which
the assembler reads to cap a run and to insert a break. This section is the reasoning.

Two kinds of template. A **build** template develops one thing across consecutive slides, a
construction advanced one step per slide, a figure that gains one element per slide, a
program built one function at a time, a derivation moved one line per slide. A **punctuation**
template stands alone and marks the boundary between runs.

Run lengths, read off real decks slide by slide.

- The comfortable band for a build run is two to four slides. Six is the ceiling for most.
- Only one continuously evolving figure, a timeline, or an evidence montage earns a long run
  of eight to twelve, because every slide there adds genuinely new structure to one picture
  and the room reads it as motion, not repetition. The convolution build in CS231n runs
  twelve. The Fibonacci-rabbit animation in MIT 6.0001 runs ten.
- The denser the per-slide text, the shorter the run. A textbook Beamer deck never ran one
  layout past four. An animation-heavy deck routinely ran six to twelve.

The break that keeps a long run from tiring the room is one low-density slide that formalizes
what the run just showed. A worked build resolves into its boxed formula or its table. A
derivation resolves into the hero equation. A code trace resolves into the payoff number. Two
punctuation slides never touch, and a repeated build never runs into a second build of a
different kind without a rest between them.

Build templates: figure-left, figure-right, figure-full, compare, worked-step, check-visible,
derivation, code-trace, check-question, timeline, and meaning-first and recap in their
accreting forms. Everything else stands alone.

### Repetition evidence trail

- MIT 6.0001 Lec 2 and Lec 6, 6.0002 Lec 6, 2.71 Optics Lec 3, 6.047 Lec 2 (OCW).
- Strange Loop: Chacon, A Tale of Three Trees; Duey, Monads Made Easy; Ford, Functional
  Thinking; Kleppmann, Turning the Database Inside Out.
- Stanford CS231n Lecture 5 and Lecture 6; U. Toronto CSC 311 Lecture 1.
