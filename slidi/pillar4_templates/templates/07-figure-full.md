<!--
TEMPLATE 07 · figure-full
teaching-move: when the figure is the whole argument, give it the whole canvas
principles: 28 (a figure where it does work), 67 (claim beside evidence), 27 (real artifacts only), 70 (keep the reader oriented)
use-when: the figure carries the claim on its own, a full architecture diagram, a plot whose axes are the argument, a large annotated picture
min-fill:
  required: headline, figure_path, figure_alt, look_at, source_citation
rejects-if:
  - figure_path empty or not resolved in the ledger
  - figure_alt empty
  - look_at empty            # one sentence must tell the reader where to look, or a large figure is just wallpaper
  - source_citation empty
contract: >
  The headline is the claim, the figure fills the canvas, and one sentence says exactly what
  to look at in it. Filling look_at is the act of pointing, so the figure cannot become a
  large decoration. Annotation belongs on the figure itself, added at extraction time, not
  in a caption paragraph.
direct-pattern: >
  Guttag gives the knapsack-of-items figure and the food-choice figure almost the whole
  slide, with a short line naming what to see. twada runs a full-bleed metaphor image with
  one bold caption bar.
indirect-pattern: >
  One focal point. The picture is large enough to read from the back, so it is cropped to
  the part that matters rather than shrunk. Any lettering inside the figure is at least the
  size of the slide body text.
verified-against: MIT 6.0002 slides 10 to 12 and 19 (Guttag), twada release-still slide
-->
---
layout: default
class: default
---

# {{headline}}

<div class="fig-full"><img src="{{figure_path}}" alt="{{figure_alt}}"/></div>

<p>{{look_at}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
