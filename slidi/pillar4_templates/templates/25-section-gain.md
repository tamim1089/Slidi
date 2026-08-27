<!--
TEMPLATE 25 · section-gain
teaching-move: close a section by naming what the reader can now do that they could not before
principles: 58 (sections end with the gain), 39 (transfer ability, not information), 40 (judge by whether the reader can do it), 79 (parts survive alone)
use-when: the last slide of a section, gathering the `gain` lines of the ideas it taught
min-fill:
  required: headline, gain_1, gain_2
  optional: gain_3, source_citation
rejects-if:
  - gain_1 empty or gain_2 empty     # a gain slide names at least two new capabilities
  - any gain line phrased as a topic rather than a capability the reader now holds
contract: >
  Each line names a thing the reader can now do, phrased as a capability, not a topic. Filling
  them is the act of measuring the section by what it left the reader able to do, which is the
  deck's single standard. It turns a stretch of reading into a completed step.
direct-pattern: >
  Guttag ends stretches by stating what the reader can now say or do. The manuscript schema
  carries a gain line per idea for exactly this close.
indirect-pattern: >
  Each line opens with a capability, You can now, and reads as a checked box. Quiet, plain,
  and honest about what was gained, no victory lap.
verified-against: manuscript gain field, writing-approach principles 58 and 39
-->
---
layout: default
class: default
---

# {{headline}}

<ul class="gain">
  <li>{{gain_1}}</li>
  <li>{{gain_2}}</li>
  <li>{{gain_3}}</li>
</ul>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
