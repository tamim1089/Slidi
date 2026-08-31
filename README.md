# Slidi

Slidi builds educational slide decks. The goal is that the deck teaches, that every
slide is full and carries a real teaching move, and that the words sound like a
person and not a machine.

The idea that makes it work comes from systems thinking. Structure generates
behavior. You do not get a good deck by asking a clever model to make good choices.
You get it by building a system where the choices that decide quality are made by the
system, not the model. The model only triggers a run and picks from options the
system hands it. A weak model is enough, because the model never decides the design
pattern, the content health, or which figure to use.

## What the system owns, and what the model does

The system owns everything that decides quality.

- The design patterns. About 25 templates, each the visual form of a teaching move.
- The content health. A gate built from the 80 teaching principles in
  `rubric/eighty-principles.yaml`, plus a whole-slide fullness and balance check.
- The figures. A library of real figures from real sources, described, indexed, and
  ranked, with variants ready to pick.
- The teaching order, and the re-plan loop that fixes a slide instead of shipping it
  broken.

The model does two things. It triggers a run, and it picks. It picks a template from
the set the system offers, it picks a figure from the ranked variants, and it fills
the text slots the template asks for. Nothing it picks can make a slide empty or
ugly, because the system will not render one that is.

## The four pillars

1. Manuscript. Before any slide, Slidi writes a teaching manuscript held to the 80
   principles. Slides are cut from it, so there is always real content to place.
   `slidi/pillar1_manuscript/`
2. Templates. About 25 tested layouts, each a teaching move, none able to render half
   empty. `slidi/pillar4_templates/`
3. Writing. An editor pass that strips machine writing and holds the voice.
   `slidi/pillar3_writing/`
4. Figures. Download, convert with Jina, extract, describe with a vision model, index,
   and pick. Real pictures only. `slidi/pillar2_figures/`

## The gate

Nothing renders until the manuscript passes the 80-principle rubric, every slide fills
its frame, every figure is real and load bearing, every idea follows the teaching
order, and the prose passes the editor. A slide that fails is re-planned, not shipped.
`slidi/gate/`

## Status

Rebuilt from scratch. Pillar 1 is first. The old attempt was removed and lives in git
history.


## Notes

Figures are produced by the pipeline in `tools/`.
