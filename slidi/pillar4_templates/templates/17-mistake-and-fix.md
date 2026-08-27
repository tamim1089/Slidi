<!--
TEMPLATE 17 · mistake-and-fix
teaching-move: show a wrong turn and its fix, so the reader learns judgment
principles: 46 (mistakes into lessons), 66 (show the reasoning that failed), 19 (admit confusion), 65 (effect apart from artifact)
use-when: the idea has a common wrong path worth naming, or the work hit a snag that taught something
min-fill:
  required: headline, wrong, why, fix
  optional: source_citation
rejects-if:
  - wrong empty              # there is no lesson without the wrong turn
  - fix empty                # a named mistake with no fix leaves the reader stuck
contract: >
  The wrong line states the tempting mistake, the why line says how it fails, and the fix
  line gives the correction. Filling all three turns an error into a lesson, so the slide
  teaches what to watch for rather than hiding a clean surface. The wrong bit is marked, the
  fix sits behind a rule below it.
direct-pattern: >
  Guttag titles a slide Are We Just Being Stupid, names the tempting hope, then corrects it,
  no, the problem is exponential. The wrong idea is shown being replaced, not hidden.
indirect-pattern: >
  The single highlight marks the wrong part, struck through. The fix is plain and sits apart
  behind a left rule. The tone admits the mistake without drama.
verified-against: MIT 6.0002 slide 17 Are We Just Being Stupid (Guttag), writing-approach principles 46 and 66
-->
---
layout: default
class: default
---

# {{headline}}

<div class="mistake">
  <p class="wrong"><span class="bad">{{wrong}}</span></p>
  <p class="why">{{why}}</p>
  <p class="fix">{{fix}}</p>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
