<!--
TEMPLATE 04 · meaning-first
teaching-move: state what the thing means, in plain words, before any machinery
principles: 4 (meaning before machinery), 6 (the whole before the parts), 16 (short plain words), 75 (one sentence to keep)
use-when: after the analogy, carrying the idea's `plain` field, before the formal slide
min-fill:
  required: headline, lede
  optional: support, source_citation
rejects-if:
  - lede empty             # the plain meaning is the whole point of this slide
contract: >
  The lede is one plain sentence that says what the thing is and why anyone would care.
  Writing it is stating the meaning a reader could repeat from memory, so the slide holds
  a real idea, not a symbol waiting to be explained.
direct-pattern: >
  twada sets one large plain sentence and nothing else. Guttag states what an optimization
  model is in words before the sum appears two slides on.
indirect-pattern: >
  Large type, short line length, much air. One sentence carrying the load reads as a person
  who knows the single thing worth saying. No symbol on this slide by design.
verified-against: twada Quality and Speed statement slides, MIT 6.0002 slide 9 (Guttag)
-->
---
layout: default
class: default
---

# {{headline}}

<p class="lede">{{lede}}</p>

<p>{{support}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
