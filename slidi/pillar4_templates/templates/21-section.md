<!--
TEMPLATE 21 · section
teaching-move: mark a new part, and say what it will let the reader do
principles: 74 (structure visible), 34 (link the section to the whole), 58 (name the gain), 51 (keep the goal in view)
use-when: the boundary between parts of the deck, carrying the part's claim and its promised gain
min-fill:
  required: number, headline, gain
rejects-if:
  - headline empty           # a section marker with four words and no claim is a dead canvas
  - gain empty               # the section must promise what the reader will gain, or it does no work
contract: >
  The number places the part, the headline is the part's claim, and the gain line says what
  the reader will be able to do by its end. Filling the gain is what keeps this from being an
  empty divider, so the marker carries a promise, not just a label. Light, never reversed,
  because a dark divider before white content slides reads as a template.
direct-pattern: >
  atty303 marks each part with a large section number and a plain part name. This template
  keeps that placement but adds the claim and the gain, so the slide teaches the shape of the
  deck rather than pausing it for nothing.
indirect-pattern: >
  The number is large and grey, the claim carries the weight, the gain sits quiet below.
  White canvas. A section marker earns its place only by promising a capability.
verified-against: atty303 section markers, slidev-ultimate Part 8.2 and 16.4 (lecture register)
-->
---
layout: section
class: section
---

<div class="num">{{number}}</div>

# {{headline}}

<p class="gain">{{gain}}</p>

<!--
{{narration}}
-->
