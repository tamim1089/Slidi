<!--
TEMPLATE 14 · big-number
teaching-move: give one concrete, picturable number, then say what it means
principles: 43 (numbers concrete before abstract), 2 (concrete before symbolic), 63 (units and scales concrete), 21 (never oversell)
use-when: a single number carries the point, a cost, a count, a size, a speed the reader should feel
min-fill:
  required: headline, number, say
  optional: unit, source_citation
rejects-if:
  - number empty
  - say empty                # a number with no meaning is a statistic, not a teaching move
contract: >
  The number is large and concrete, the say line is what it means in the reader's terms.
  Filling say is the act of turning a figure into a felt fact, so the number cannot stand
  alone as a boast. The claim is stated at the strength the number supports, no more.
direct-pattern: >
  Guttag prints the power-set size, 1,267,650,600,228,229,401,496,703,205,376, at full
  length so the reader feels why brute force is hopeless. The number is the argument.
indirect-pattern: >
  The number is by far the largest thing on the canvas and the eye lands on it first. The
  meaning line is plain and short. One number per slide, never a wall of them.
verified-against: MIT 6.0002 slide 16 Often Not Practical (Guttag)
-->
---
layout: default
class: default
---

# {{headline}}

<div class="bignum">
  <div class="num">{{number}}<span class="unit">{{unit}}</span></div>
  <p class="say">{{say}}</p>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
