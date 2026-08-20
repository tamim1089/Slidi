# Pipeline notes

## figure_metrics.py

Classical measurement only. No model.

Two features carry the classifier, and they were arrived at by measuring, not by
intuition. The first attempt scored stroke straightness and row periodicity and
got 4/10: a curve diagram has no straight strokes, and any figure with labelled
rows looks periodic. What separates prose from a diagram is:

  glyph_ink   share of ink in glyph-sized connected components
  wide_rows   share of rows whose ink spans >55% of the width after a
              horizontal dilation of about one glyph width

Prose: glyph_ink near 1.0 and wide_rows above 0.30. A diagram has ink in
components far larger than a glyph, and few rows spanning the width.

Measured on `tests/figure_cases.tsv`: 19/20 class, 19/20 action.

An earlier version split accepted figures into `table` and `diagram`. It scored
14/20 against 19/20 and both branches ended in `accept`, so the split was
deleted rather than tuned. The taxonomy is now figure / framed / prose / sparse,
mapping to accept / review / reject.

## slidi_extract.py

  phase 1  caption anchor    figurehead; high recall, no content check
  phase 2  vector regions    drawing operators straight from the PDF, so a
                             figure with no caption is still found, and a
                             multi-panel figure yields its panels separately
  phase 3  content gate      figure_metrics; drops the prose slabs
  phase 4  dedupe            12x12 perceptual hash, Hamming <= 6
  phase 5  legibility        glyph height, and the widest safe display width

Phase 2 is the reason a nine-panel figure stops being unusable: it returns the
panels, and a panel at full size beats a whole figure at 30%.

## slidi_legibility.py

Parses the deck stylesheet for the largest non-title font, works out each
figure's display width from the layout classes, measures the lettering in the
image, and compares. Excluding the title matters: it is always the largest text
and including it would make the rule trivially strict.
