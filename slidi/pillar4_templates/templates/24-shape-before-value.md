<!--
TEMPLATE 24 · shape-before-value
teaching-move: describe the shape of a result before pinning the exact number
principles: 64 (shape before value), 69 (show the relationship, then name it), 43 (numbers concrete before abstract), 70 (keep the reader oriented)
use-when: a result has a qualitative shape, rises then falls, switches sharply, that the reader should feel before the number
min-fill:
  required: headline, shape, value_num, value_meaning
  optional: figure_path, figure_alt, source_citation
rejects-if:
  - shape empty              # the qualitative shape must come first
  - value_num empty          # the slide settles on a real number
contract: >
  The shape line describes what the result does in words, rises then falls, before any figure
  the reader remembers. The value line gives the precise number the shape settles to. Filling
  shape before value is the act of giving the reader the memorable form first, so the number
  hangs on a shape rather than floating alone.
direct-pattern: >
  twada draws the causal loop between quality and speed before quantifying it. The writing
  approach describes rise-then-fall before the exact critical speed.
indirect-pattern: >
  The shape is stated plainly or sketched, then the number lands after it. The number is the
  smaller element, because the shape is what the reader carries away.
verified-against: writing-approach principles 64 and 69, twada causal-loop slide
-->
---
layout: default
class: default
---

# {{headline}}

<p class="lede">{{shape}}</p>

<div class="fig-row">
  <figure><img src="{{figure_path}}" alt="{{figure_alt}}"/></figure>
  <div class="fig-note">
    <p class="value"><span class="num">{{value_num}}</span> {{value_meaning}}</p>
  </div>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
