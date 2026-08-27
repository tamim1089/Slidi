<!--
TEMPLATE 19 · check-question
teaching-move: ask the reader one question, then give its answer as the next thing
principles: 68 (a question only when its answer is the next thing), 32 (repeat core ideas), 40 (judge by whether the reader can do it), 60 (one idea at a time)
use-when: a retrieval checkpoint through the middle of the deck, the manuscript's spaced check moments
min-fill:
  required: headline, question, answer
  optional: source_citation
rejects-if:
  - question empty
  - answer empty             # a question with no answer on the slide is filler, banned by principle 68
contract: >
  The question asks the reader to reach for the idea, and the answer is given directly below
  it, never withheld. Filling the answer is what makes the question honest, so this can never
  become a standalone question hanging on an empty canvas. It tests whether the reader can now
  do the thing, which is the deck's single standard.
direct-pattern: >
  Guttag runs Question 1, Question 2, Question 3 as small checkpoints through the lecture,
  and titles a slide with a question he answers on the very next line, Alas, no.
indirect-pattern: >
  The question is set apart between two hairlines, the answer plain beneath it. This is a
  lecture move, where a pause to retrieve is content, not the conference-talk empty question.
verified-against: MIT 6.0002 checkpoints and slide 17 (Guttag), slidev-ultimate Part 16.4 the lecture
-->
---
layout: default
class: default
---

# {{headline}}

<div class="checkpoint">
  <p class="q">{{question}}</p>
  <p class="a">{{answer}}</p>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
