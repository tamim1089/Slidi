<!--
TEMPLATE 23 · define-term
teaching-move: define a term the first time it appears, plainly, with the smallest example
principles: 31 (define the term at first use), 5 (name the part in plain language), 60 (one new idea at a time), 71 (one name per thing)
use-when: a new term from the idea's `new_terms` enters, and needs its plain first-use definition
min-fill:
  required: headline, term, plain
  optional: plain_name, example, source_citation
rejects-if:
  - term empty
  - plain empty              # the term must be given in plain language before it is used
contract: >
  The term is the word, the plain line is what it means in ordinary language, and the example
  is the smallest case that shows it. Filling plain is the act of defining before using, so a
  term never appears in the deck's prose before it has been named here. One term per slide, so
  the reader meets one new idea at a time.
direct-pattern: >
  twada sets each term with its plain gloss beside it, Testability, ease of testing. atty303
  leads a bullet with the mono term and follows with a plain description.
indirect-pattern: >
  The term is set in mono, the plain name a quiet grey tag, the example short. One term, one
  slide, so the definition is not crowded by a second new thing.
verified-against: twada maintainability terms slide, atty303 domain terms, writing-approach principles 31 and 5
-->
---
layout: default
class: default
---

# {{headline}}

<div class="termdef">
  <div class="term">{{term}}</div>
  <p class="plain">{{plain}} <span class="name">{{plain_name}}</span></p>
  <p class="eg">{{example}}</p>
</div>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
