<!--
TEMPLATE 13 · intuition-then-mechanism
teaching-move: teach a hard idea twice, the feeling first, then the real mechanism
principles: 24 (teach the hardest twice), 25 (anchor intuition in a feeling), 26 (back intuition with mechanism), 55 (ground in a picture)
use-when: an idea marked hard, which the manuscript requires to carry both an intuition pass and a mechanism pass
min-fill:
  required: headline, intuition, mechanism
  optional: figure_path, figure_alt, source_citation
rejects-if:
  - intuition empty          # the feeling must land before the rigour
  - mechanism empty          # an intuition left alone is a hand wave, not teaching
contract: >
  The first line gives the reader a reason to expect the result, in a familiar feeling. The
  second gives the genuine reason it is true. Filling both is the act of backing intuition
  with mechanism, so a hard idea can never ship as a feeling with no proof behind it.
direct-pattern: >
  twada gives the plain reason lower quality slows a team, then the mechanism, rework is time
  not spent learning. The feeling comes first and the mechanism holds it up.
indirect-pattern: >
  Two short passages, the intuition slightly larger, the mechanism plain and exact. The order
  is fixed, feeling then reason, because the reverse loses the reader who needed the feeling.
verified-against: writing-approach principles 24 to 26, twada quality-to-speed slides
-->
---
layout: default
class: default
---

# {{headline}}

<p class="lede">{{intuition}}</p>

<div class="fig-row">
  <figure><img src="{{figure_path}}" alt="{{figure_alt}}"/></figure>
  <div class="fig-note">
    <p>{{mechanism}}</p>
  </div>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
