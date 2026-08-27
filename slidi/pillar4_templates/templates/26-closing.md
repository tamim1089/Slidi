<!--
TEMPLATE 26 · closing
teaching-move: end by stating what was achieved and what still limits it, no victory lap
principles: 78 (ending faithful not triumphant), 39 (transfer ability), 40 (the reader can do it alone), 80 (single standard)
use-when: the last slide of the deck, exactly once
min-fill:
  required: headline, achieved, still_limits
  optional: source_citation
rejects-if:
  - achieved empty
  - still_limits empty       # a faithful ending states the limit, a triumphant one hides it
contract: >
  The achieved line states what the deck delivered, the still_limits line states what it does
  not. Filling still_limits is what keeps the ending honest, so the close cannot become a
  thank-you or a boast. The last thing on screen is the result and its edge, not the word
  thanks.
direct-pattern: >
  twada closes on the resolved claim, not a summary of itself. A faithful ending leaves the
  reader trusting the whole deck.
indirect-pattern: >
  Two plain lines, the achievement and its limit, given equal weight. White canvas, no
  thank-you slide, because the last frame stays up during questions and should be the result.
verified-against: writing-approach principles 78 and 80, slidev-ultimate Part 8.2
-->
---
layout: cover
class: closing
---

# {{headline}}

<p class="lede">{{achieved}}</p>

<p><span class="hl">Still open.</span> {{still_limits}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
