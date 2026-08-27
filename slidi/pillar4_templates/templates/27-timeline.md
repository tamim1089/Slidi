<!--
TEMPLATE 27 · timeline
teaching-move: tell history as a chain where each event causes the next
principles: 22 (history as cause and effect), 23 (history load bearing), 33 (dependency order), 77 (let the theory pay off)
use-when: a short history explains a present result, three to five events, each causing the next
min-fill:
  required: headline, when_1, cause_1, then_1, when_2, cause_2, then_2
  optional: when_3, cause_3, then_3, when_4, cause_4, then_4, payoff, source_citation
rejects-if:
  - fewer than two events filled
  - any event that is a name and a date with no cause and no effect    # history here is a chain, not a list
contract: >
  Each row is one event, a cause and the effect it set up, so the reader follows a story with
  reasons rather than a timeline to memorise. The payoff line names the present result the
  history explains. Filling cause and effect for each event is what keeps this load bearing,
  so no event is ornament. Empty later rows are dropped.
direct-pattern: >
  The writing approach ends its history by revealing that two objects are secretly the same,
  which is what makes the later result understandable. Each event earns its place by causing
  the next.
indirect-pattern: >
  The date is a small grey marker to the left, the cause plain, the effect quieter. The chain
  reads down the slide, each link resting on the one above it.
verified-against: writing-approach principles 22, 23, 77
-->
---
layout: default
class: default
---

# {{headline}}

<ul class="timeline">
  <li><span class="when">{{when_1}}</span><span class="cause">{{cause_1}}</span> <span class="then">{{then_1}}</span></li>
  <li><span class="when">{{when_2}}</span><span class="cause">{{cause_2}}</span> <span class="then">{{then_2}}</span></li>
  <li><span class="when">{{when_3}}</span><span class="cause">{{cause_3}}</span> <span class="then">{{then_3}}</span></li>
  <li><span class="when">{{when_4}}</span><span class="cause">{{cause_4}}</span> <span class="then">{{then_4}}</span></li>
</ul>

<p>{{payoff}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
