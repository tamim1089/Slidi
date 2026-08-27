<!--
TEMPLATE 22 · quote
teaching-move: give a passage from a source, then explain it rather than lean on it
principles: 73 (explanation over citation), 29 (cite where the reader stands), 30 (sourcing effortless), 22 (history as cause and effect)
use-when: a source says the thing better than a paraphrase, and the deck explains what it means
min-fill:
  required: headline, quote, cite, src_say
  optional: cover_path, cover_alt
rejects-if:
  - quote empty
  - cite empty               # a quote with no source is not evidence, it is a claim in disguise
  - src_say empty            # the citation is a door, the deck must still explain the idea
contract: >
  The quote is the passage, the cite names its source and page, and the src_say line explains
  what it means in the deck's own words. Filling src_say is what keeps the citation a door and
  not a substitute for teaching. The optional cover shows the book, so the source is a real
  object the reader could open.
direct-pattern: >
  twada quotes a book passage at size, prints the title and page numbers under it, and shows
  the book cover beside it. The quote is explained, not left to carry the point alone.
indirect-pattern: >
  The passage is large serif, the source small and grey below. A book cover thumbnail makes
  the source concrete. The single highlight, if any, marks the phrase the explanation turns on.
verified-against: twada Quality and Speed quote slide with cover and pp.49-50 citation
-->
---
layout: default
class: default
---

# {{headline}}

<div class="quote-row">
  <div class="quote-block">
    <p>{{quote}}</p>
    <p class="src-say">{{src_say}}</p>
  </div>
  <figure class="quote-cover"><img src="{{cover_path}}" alt="{{cover_alt}}"/></figure>
</div>

<div class="refs">{{cite}}</div>

<!--
{{narration}}
-->
