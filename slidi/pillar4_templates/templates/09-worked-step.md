<!--
TEMPLATE 09 · worked-step
teaching-move: work the result in front of the reader, one numbered step at a time
principles: 7 (show the result being built), 44 (a worked example with real values), 8 (no step waved away), 76 (do not hide the labor)
use-when: the idea's `worked_example` runs as a short ordered build, an algorithm, a procedure, a derivation of a plan
min-fill:
  required: headline, step_1, step_2
  optional: step_3, step_4, step_5, closing, source_citation
rejects-if:
  - step_1 empty or step_2 empty     # a worked build needs at least two real steps
  - any filled step that only restates the headline
contract: >
  Each step is one real move with real values, numbered so the reader can follow the build.
  Filling the steps is the act of doing the work in the open, so nothing on the slide can be
  asserted and taken on faith. Empty later steps are dropped, they do not render as blanks.
direct-pattern: >
  Guttag's brute-force slide walks three numbered steps, enumerate, remove, choose, each a
  real move. His greedy code is a build the reader watches assemble.
indirect-pattern: >
  Real number badges, not decoration. Steps are short and even in weight. The reader who
  watched the build can rebuild it, which is the whole point.
verified-against: MIT 6.0002 slide 15 Brute Force Algorithm (Guttag)
-->
---
layout: default
class: default
---

# {{headline}}

<ol class="steps">
  <li>{{step_1}}</li>
  <li>{{step_2}}</li>
  <li>{{step_3}}</li>
  <li>{{step_4}}</li>
  <li>{{step_5}}</li>
</ol>

<p>{{closing}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
