<!--
TEMPLATE 02 · map
teaching-move: place the topic in the world, then narrow to it in small steps
principles: 10 (place before specifics), 11 (narrow gradually), 72 (the map earns its length), 34 (link to the whole)
use-when: the second slide, once, carrying the deck's `map` field. Required by the manuscript gate.
min-fill:
  required: headline, map_prose, narrow_from, narrow_mid, narrow_here
rejects-if:
  - map_prose empty            # a map with no placement is an agenda, which is banned
  - narrow_here empty          # the narrowing must land on this deck's exact topic
contract: >
  The narrowing runs from a wide field, through one motivated step, to the exact topic
  of this deck, marked as where we are. Filling the three narrow slots is the act of
  showing the reader why this smaller topic is the one worth looking at, so the slide
  cannot become a catalogue or a bare list of parts.
direct-pattern: >
  Guttag opens by placing computation in the world, then narrows to optimization models
  before any knapsack. The placement is prose a person could say, not a bullet list.
indirect-pattern: >
  One idea, much air. The reader who knows where they stand on the map never feels lost
  in the detail later. The `here` step is the single highlight on the slide.
verified-against: MIT 6.0002 Lecture 1, slides 6 to 9 (Guttag)
-->
---
layout: default
class: map
---

# {{headline}}

<p class="map-prose">{{map_prose}}</p>

<div class="narrow">
  <span class="step">{{narrow_from}}</span>
  <span class="sep">&rsaquo;</span>
  <span class="step">{{narrow_mid}}</span>
  <span class="sep">&rsaquo;</span>
  <span class="here">{{narrow_here}}</span>
</div>

<!--
{{narration}}
-->
