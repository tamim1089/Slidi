<!--
TEMPLATE 15 · data-table
teaching-move: lay real numbers in a table so the reader scans a column and sees a pattern
principles: 67 (claims beside evidence), 47 (observation apart from conclusion), 52 (essential apart from incidental), 63 (units concrete)
use-when: a comparative claim where a table is stronger than any figure, at least three rows
min-fill:
  required: headline, table_html, reading
  optional: source_citation
rejects-if:
  - table_html empty or under three rows      # two rows are a sentence, not a table
  - reading empty                             # the slide must say what the column shows
contract: >
  The table is emitted as real HTML, header row then at least three body rows of comparable
  quantities, with units in the cells. The reading line says what the pattern down a column
  means. Filling the reading is the act of drawing the conclusion, so the table is evidence
  for a claim and never decoration. Cells are short enough not to wrap. Numbers use tabular
  figures so a column aligns.
direct-pattern: >
  Guttag's menu table sets value and calories per food in a clean booktabs grid, then ties
  it to the program. atty303 gives a code-size table read down its columns.
indirect-pattern: >
  Three rules only, no vertical lines, no zebra, no fills. A caveat about a number sits in
  the table body where it is read with the number, not in a footnote below.
verified-against: MIT 6.0002 slide 20 A Menu (Guttag), atty303 codebase-size slide, slidev-ultimate Part 7
-->
---
layout: default
class: default
---

# {{headline}}

{{table_html}}

<p>{{reading}}</p>

<div class="refs">{{source_citation}}</div>

<!--
{{narration}}
-->
