<!--
TEMPLATE 01 · title
teaching-move: place the topic and set the human voice before any content
principles: 10 (place the topic), 75 (the one sentence to keep), 12 (human voice), 18 (writer present), 35 (one voice)
use-when: the first slide of every deck, exactly once
min-fill:
  required: headline, spine, presenter
  optional: affiliation, date
rejects-if:
  - headline empty
  - spine empty          # the deck must hang on one sentence, and an empty spine means it has no thesis
contract: >
  The spine slot is the deck's keep-sentence, the one line the whole deck proves.
  Writing it is choosing what the deck is about, so a title cannot be filled without
  stating the thesis, and it cannot render as a bare topic label.
direct-pattern: >
  Guttag 6.0002 cover: a large left-set title, a thin idea, presenter and affiliation
  small and grey below, most of the canvas left open. Kept white, not reversed.
indirect-pattern: >
  Title type is about twice the body size and the eye lands on it first. White cover,
  because a dark cover before white content slides reads as a template. Air is fine here:
  a cover is the one slide that earns its emptiness.
verified-against: MIT 6.0002 Lecture 1 (Guttag), speakerdeck covers (twada, atty303)
-->
---
layout: cover
class: cover
---

# {{headline}}

<p class="spine">{{spine}}</p>

<p class="by">{{presenter}}<br>{{affiliation}}<br>{{date}}</p>

<!--
{{narration}}
-->
