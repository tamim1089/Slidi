<!--
TEMPLATE 18 · caveat
teaching-move: flag a limit or an assumption plainly, and keep real from artifact
principles: 20 (state caveats plainly), 65 (effect apart from artifact), 47 (observation apart from conclusion), 36 (honesty over polish)
use-when: the idea's `caveats` field is present, a weakening assumption, a limit, a place the method could mislead
min-fill:
  required: headline, claim, caveat
  optional: still_holds, source_citation
rejects-if:
  - claim empty
  - caveat empty             # the whole slide is the limit stated plainly
contract: >
  The claim line is what was shown, the caveat line is where it weakens, stated directly and
  not buried. The still_holds line says what survives the caveat. Filling the caveat is the
  act of admitting the limit, so a result is never oversold. This keeps what is real apart
  from what is an artifact of the method.
direct-pattern: >
  Guttag notes that git deduplicates files under the hood, so a snapshot is not a full copy,
  the caveat stated as plainly as the claim. The manuscript schema carries a caveats field.
indirect-pattern: >
  The caveat gets the same weight as the claim, not a footnote. The single highlight marks
  the exact condition that limits the result. Admitting the limit is what makes it believed.
verified-against: manuscript SCHEMA caveats field, writing-approach principles 20 and 65
-->
---
layout: default
class: default
---

# {{headline}}

<p class="lede">{{claim}}</p>

<div class="check">
  <p class="expect"><span class="hl">Caveat.</span> {{caveat}}</p>
</div>

<p>{{still_holds}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
