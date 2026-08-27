<!--
TEMPLATE 11 · equation-callouts
teaching-move: give the formal expression only after naming each part in plain words
principles: 4 (meaning before machinery), 5 (name each part in plain language), 53 (explain the notation choice), 2 (concrete before symbolic)
use-when: the idea's `formal` field, reached only after the analogy, plain, worked, and figure slides
min-fill:
  required: headline, equation, term_1_sym, term_1_name, term_2_sym, term_2_name
  optional: term_3_sym, term_3_name, term_4_sym, term_4_name, note, source_citation
rejects-if:
  - equation empty
  - fewer than two term callouts filled     # every symbol in the equation gets a plain name
contract: >
  Every symbol in the equation carries a plain-language name set beside it in the callout
  row. Filling the callouts is the act of naming the parts, so the equation can never appear
  as raw notation with no meaning attached. The equation renders through the Kt component so
  it is real typeset math, never ASCII with carets.
direct-pattern: >
  Guttag frames the sum with plain words above it, find a V that maximises, subject to the
  constraint that, and keeps the symbols to a minimum. The formal slide comes after the
  concrete backpack, not before it.
indirect-pattern: >
  The equation is centred and large, the callouts a quiet grey row beneath. The plain name
  sits by the symbol so the eye does not shuttle to a paragraph. Math after meaning, always.
verified-against: MIT 6.0002 slide 14 0/1 Knapsack Formalized (Guttag), slidev-ultimate Part 6.5 and 14.4
-->
---
layout: default
class: default
---

# {{headline}}

<Kt block f="{{equation}}"/>

<div class="ann">
  <div><b>{{term_1_sym}}</b> {{term_1_name}}</div>
  <div><b>{{term_2_sym}}</b> {{term_2_name}}</div>
  <div><b>{{term_3_sym}}</b> {{term_3_name}}</div>
  <div><b>{{term_4_sym}}</b> {{term_4_name}}</div>
</div>

<p>{{note}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
