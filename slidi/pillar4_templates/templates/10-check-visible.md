<!--
TEMPLATE 10 · check-visible
teaching-move: show the verification, so the reader learns to trust a result by checking it
principles: 45 (checks visible), 7 (show the result being built), 76 (do not hide the labor), 47 (observation apart from conclusion)
use-when: the idea's `worked_example.check` field is present, a command whose output confirms the claim
min-fill:
  required: headline, command, expected, reading
  optional: source_citation
rejects-if:
  - command empty            # a check with no way to run it is not a check
  - expected empty           # the reader must see what a passing check looks like
  - reading empty            # the slide must say what the output proves
contract: >
  The command is what the reader runs, the expected line is what they should see, and the
  reading says what that proves. Filling all three turns verification into teaching the
  reader can repeat, so the check cannot be a claim taken on faith.
direct-pattern: >
  Guttag shows the output that confirms a step rather than asserting it held. The manuscript
  schema carries a check line for exactly this move.
indirect-pattern: >
  The command sits in mono behind a left rule, the expected result in plain text under it.
  No fill, one rule. The reading separates what was seen from what it means.
verified-against: manuscript SCHEMA worked_example.check, slidev-ultimate Part 14.6
-->
---
layout: default
class: default
---

# {{headline}}

<div class="check">
  <p class="cmd">{{command}}</p>
  <p class="expect">{{expected}}</p>
</div>

<p>{{reading}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
