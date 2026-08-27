<!--
TEMPLATE 16 · code-trace
teaching-move: show real code and point at the line the claim is about
principles: 7 (show the result being built), 45 (checks visible), 76 (do not hide the labor), 44 (real values), 5 (name the part in plain words)
use-when: the idea is carried by a short program, ten lines at most, run as written
min-fill:
  required: headline, lang, code, focus_note
  optional: highlight_lines, output_line, source_citation
rejects-if:
  - code empty
  - focus_note empty         # the reader must be told which line matters and why
  - code longer than about ten lines    # trim to the lines that carry the point
contract: >
  The code block is real and runs as written, with line numbers on. The highlight_lines slot
  names the lines the claim turns on, so the annotation sits on the artifact, not in a
  paragraph. The focus_note says what those lines do in plain words. The output line shows
  the real result. Filling focus_note is the act of pointing, so code is never pasted as
  decoration.
direct-pattern: >
  Guttag draws red arrows straight onto the greedy code, pointing at the sort line and the
  loop that changed, and highlights the keyFunction parameter in red. The annotation is on
  the code, and the plain reading is beside it.
indirect-pattern: >
  Mono, generous line spacing, one accent on the line under discussion. The real output is
  shown in a comment, not asserted. Ten lines is the ceiling, imports stripped.
verified-against: MIT 6.0002 slides 21 to 24 greedy implementation (Guttag), slidev-ultimate Part 14.6
-->
---
layout: default
class: default
---

# {{headline}}

```{{lang}} {{highlight_lines}}
{{code}}
```

<div class="fig-row">
  <div class="fig-note">
    <p>{{focus_note}}</p>
    <p class="cmd">{{output_line}}</p>
  </div>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
