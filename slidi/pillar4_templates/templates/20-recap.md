<!--
TEMPLATE 20 · recap
teaching-move: restate the sentences worth keeping, so the reader can find them later
principles: 32 (repeat core ideas), 42 (rest after a climb), 75 (the sentence to keep), 51 (keep the goal in view)
use-when: after a dense stretch, or at a natural pause, gathering the keep_sentence lines of the ideas just taught
min-fill:
  required: headline, keep_1, keep_2
  optional: keep_3, keep_4, source_citation
rejects-if:
  - keep_1 empty or keep_2 empty     # a recap of one line is not a recap
  - any keep line that introduces a new idea    # a recap restates, it does not teach new material
contract: >
  Each line is one plain sentence a reader could repeat from memory, taken from the ideas
  just taught. Filling them is the act of gathering what to keep, so the slide gives the
  reader a rest and a place to stand, never new load. Empty lines are dropped.
direct-pattern: >
  The pattern follows the writing approach, a hard passage followed by a plain restatement so
  the understanding settles before the next demand.
indirect-pattern: >
  Short even lines, one marker each, generous spacing. No figure, no equation, by design.
  This is the breath between climbs, and it reads as calm on purpose.
verified-against: writing-approach principles 32, 42, 75, manuscript keep_sentence field
-->
---
layout: default
class: default
---

# {{headline}}

<ul class="recap">
  <li>{{keep_1}}</li>
  <li>{{keep_2}}</li>
  <li>{{keep_3}}</li>
  <li>{{keep_4}}</li>
</ul>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
