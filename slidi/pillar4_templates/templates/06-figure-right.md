<!--
TEMPLATE 06 · figure-right
teaching-move: the mirror of 05, text leading on the left, figure landing on the right
principles: 28 (a figure where it does work), 67 (claim beside evidence), 27 (real artifacts only), 29 (cite where the reader stands)
use-when: same as 05, chosen for rhythm so the deck does not put every figure on the same side, or when the reading runs text-then-picture
min-fill:
  required: headline, figure_path, figure_alt, claim_note, source_citation
  optional: consequence
rejects-if:
  - figure_path empty or not resolved in the ledger
  - figure_alt empty
  - claim_note empty
  - source_citation empty
contract: >
  Identical contract to 05. The only change is the side the figure lands on, set by the
  figright class, which reverses the row. Alternating sides across a deck keeps the layout
  from reading as a fixed template.
direct-pattern: >
  Guttag varies figure placement across a lecture rather than pinning every image to one
  side, which keeps consecutive slides from looking stamped.
indirect-pattern: >
  A deck that always puts the figure on the same side reads as generated. A considered deck
  alternates. Keep the note column min-width so it never collapses to one word per line.
verified-against: MIT 6.0002 (Guttag), slidev-ultimate Part 11.4 and 14.1
-->
---
layout: default
class: default
---

# {{headline}}

<div class="fig-row figright">
  <figure><img src="{{figure_path}}" alt="{{figure_alt}}"/></figure>
  <div class="fig-note">
    <p>{{claim_note}}</p>
    <p>{{consequence}}</p>
  </div>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
