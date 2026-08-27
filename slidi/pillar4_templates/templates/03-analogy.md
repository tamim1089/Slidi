<!--
TEMPLATE 03 · analogy
teaching-move: begin the idea from something the reader already owns
principles: 1 (begin from what the reader owns), 2 (concrete before symbolic), 69 (show the thing, then name it), 55 (ground the abstraction in a picture)
use-when: the first slide of a new idea, carrying the idea's `analogy` field
min-fill:
  required: headline, known_label, known, newthing_label, newthing
  optional: figure_path, figure_alt, source_citation
rejects-if:
  - known empty            # with no familiar anchor this is not an analogy, it is a definition
  - newthing empty         # the mapping must reach the new idea, or the analogy does no work
contract: >
  The left panel is a thing the reader already knows. The right panel is the new idea it
  maps onto. Filling both is the act of tying the unfamiliar to the familiar before any
  symbol appears, so the slide cannot open cold on notation.
direct-pattern: >
  Guttag draws the knapsack as a real backpack surrounded by real objects before any
  V and W appear. twada uses a bomb-defusing still to stand for a risky release. The
  concrete picture leads, the formal name follows on a later slide.
indirect-pattern: >
  The known thing gets equal or greater weight than the new one. A short arrow, not a
  paragraph, carries the mapping. The reader feels the thing before it earns a symbol.
verified-against: MIT 6.0002 slides 10 to 12 (Guttag), twada Quality and Speed release still
-->
---
layout: default
class: default
---

# {{headline}}

<div class="maps">
  <div class="known">
    <h3>{{known_label}}</h3>
    <p>{{known}}</p>
  </div>
  <span class="arrow">&rarr;</span>
  <div class="newthing">
    <h3>{{newthing_label}}</h3>
    <p>{{newthing}}</p>
  </div>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
