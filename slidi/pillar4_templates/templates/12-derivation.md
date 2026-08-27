<!--
TEMPLATE 12 · derivation
teaching-move: carry a short derivation through in full, aligned, no step waved away
principles: 8 (derivations complete), 7 (show the result being built), 9 (hard truths emerge from the work), 42 (rest after a climb)
use-when: a result falls out of two or three algebra steps the reader should watch happen
min-fill:
  required: headline, derivation, lands_on
  optional: from_line, source_citation
rejects-if:
  - derivation empty
  - lands_on empty           # the derivation must end on a plain restatement of what it showed
  - derivation carrying more than three relational steps    # a longer derivation is two slides or a handout
contract: >
  The derivation is a real aligned sequence, at most three steps, each following from the
  last. The lands_on line restates in plain words what the algebra just showed, the rest
  after the climb. Filling lands_on is the act of letting the result settle, so a dense
  derivation never ends cold. All math renders through the Kt component.
direct-pattern: >
  Guttag splits and carries expressions rather than asserting the endpoint. twada shows the
  causal step from lower quality to longer lead time as a chain, not a claim.
indirect-pattern: >
  Aligned on the relational operator so the eye tracks one column. Three steps at most on a
  canvas. A plain sentence under the algebra gives the reader room to breathe.
verified-against: slidev-ultimate Part 6.6 and 14, writing-approach principle 8
-->
---
layout: default
class: default
---

# {{headline}}

<p>{{from_line}}</p>

<Kt block f="{{derivation}}"/>

<p>{{lands_on}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
