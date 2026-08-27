<!--
TEMPLATE 08 · compare
teaching-move: set two things side by side so the reader scans one against the other
principles: 47 (keep observation apart from conclusion), 64 (shape before value), 62 (the smallest telling case), 24 (two passes on a hard idea)
use-when: two figures to compare, before against after, observation against interpretation, one method against another
min-fill:
  required: headline, left_label, left_body, right_label, right_body, verdict
  optional: left_figure, left_alt, right_figure, right_alt, source_citation
rejects-if:
  - left_body and left_figure both empty
  - right_body and right_figure both empty
  - verdict empty            # a comparison must resolve into what it shows, or the reader is left holding two panels
contract: >
  Each panel holds one side, labelled. The verdict line below states what the comparison
  shows. Filling the verdict is the act of drawing the conclusion the two panels support,
  so the slide cannot end as a bare split with no reading. Equal width is correct here
  because the two are meant to be weighed against each other.
direct-pattern: >
  Guttag shows two photos with an arrow between them for a before-and-after transformation.
  twada sets seen quality against unseen quality as parallel lines.
indirect-pattern: >
  The two labels are small and grey, the bodies equal. The single highlight goes in the
  verdict, on the word the conclusion turns on. Symmetry reads as considered only when the
  two sides are genuinely parallel.
verified-against: MIT 6.0002 slide 8 (Guttag), twada quality-kinds slide
-->
---
layout: default
class: default
---

# {{headline}}

<div class="compare">
  <div class="col">
    <h3>{{left_label}}</h3>
    <figure><img src="{{left_figure}}" alt="{{left_alt}}"/></figure>
    <p>{{left_body}}</p>
  </div>
  <div class="col">
    <h3>{{right_label}}</h3>
    <figure><img src="{{right_figure}}" alt="{{right_alt}}"/></figure>
    <p>{{right_body}}</p>
  </div>
</div>

<p>{{verdict}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
