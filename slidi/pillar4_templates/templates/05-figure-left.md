<!--
TEMPLATE 05 · figure-left
teaching-move: make the claim, and put the figure that proves it beside the words
principles: 28 (a figure where it does work), 67 (claim beside evidence), 27 (real artifacts only), 29 (cite where the reader stands), 55 (ground in a picture)
use-when: the workhorse. Any idea whose `figure` field names a real, load-bearing source.
min-fill:
  required: headline, figure_path, figure_alt, claim_note, source_citation
  optional: consequence
rejects-if:
  - figure_path empty or not resolved in the ledger    # p27, no invented figures
  - figure_alt empty                                   # every figure names what it shows
  - claim_note empty                                   # a figure with no reading is decoration
  - source_citation empty                              # p29, p30
contract: >
  The headline is a claim the figure can prove. The note says what to look at in the figure
  and what follows from it. Filling both binds the picture to the argument, so a figure can
  never sit on the slide as decoration. The figure is the element that yields if space is
  tight, never the text.
direct-pattern: >
  Guttag places each figure on the slide whose claim it supports, with the fair-use source
  line under it. The picture is the argument made visible.
indirect-pattern: >
  Figure no wider than 58 percent, note beside it, one highlight in the note on the term
  the sentence turns on. The eye lands on the claim, then the figure, then the note.
verified-against: MIT 6.0002 figure slides (Guttag), slidev-ultimate Part 14.1
-->
---
layout: default
class: default
---

# {{headline}}

<div class="fig-row">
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
