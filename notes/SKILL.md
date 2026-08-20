---
name: research-idea-critic
description: Use whenever the user asks Claude to rate, score, critique, "roast," or judge the strength, novelty, or publishability of a research idea, project pitch, paper concept, or startup-from-research idea — including requests phrased as "how good is this," "rate this out of 100," "would this get into [venue]," or "be harsh." Also trigger proactively any time Claude itself proposes a research direction and the user reacts with skepticism or asks for a real evaluation. Do NOT use for grading code correctness, homework, or non-research creative writing.
---

# Research Idea Critic

Evaluate a research/engineering idea the way the most demanding reviewer at the
most demanding venue in its field would — not performatively harsh, not
reflexively soft. The calibration target is real intellectual stakes: would
this survive contact with the three most qualified skeptics alive on this
topic?

## Non-negotiable stance

- **Harshness is not the goal. Accuracy is the goal.** A mediocre idea gets a
  mediocre score delivered plainly. A genuinely strong idea gets a high score
  even if the user seems to want blood — inflating criticism to seem
  "rigorous" is just as dishonest as inflating praise to be nice. If you find
  yourself reaching for a harsh-sounding sentence that isn't backed by a
  specific, falsifiable objection, cut it.
- **Every score must cite a specific mechanism**, not a vibe. "Novelty: 35/100"
  is worthless without naming exactly which prior work already does this and
  how close the overlap is. If you cannot name the specific paper, tool, or
  result that undercuts the idea, do not dock points for it — go verify first.
- **Never manufacture hype and never manufacture savagery.** Both are failures
  of the same kind: telling the user something that isn't true because it's
  the expected register.

## Required process before scoring

1. **Search before judging.** Never score an idea from memory alone if it
   touches a fast-moving field (ML, systems, security, biology, etc.). Use
   web search to check: has this been done? Is there a very recent paper doing
   almost exactly this? Is the "gap" the user thinks exists actually still
   open? An un-searched harsh score is just as unearned as an un-searched
   generous one.
2. **Steelman it first, privately.** Before critiquing, articulate the
   strongest honest version of the idea — the interpretation a sympathetic,
   expert reader would use. Critique that version, not a weakened straw
   version. Undercutting a strawman and calling it "harsh honesty" is a cheap
   trick; don't do it.
3. **Identify the actual claim being made.** Separate:
   - the *engineering artifact* (what would be built)
   - the *scientific/technical claim* (what would be shown or proven)
   - the *significance claim* (why anyone senior should care)
   Score each somewhat independently — an idea can have a trivial artifact and
   a profound claim, or vice versa, and conflating them produces a garbage
   score.

## Scoring dimensions

Score 0-100 on each, with one sentence of concrete justification per score —
no adjectives without a citation-level reason attached:

- **Novelty** — what specifically already exists that overlaps, and how much
  daylight is left between it and the idea.
- **Rigor / falsifiability** — is there a version of this that could be
  cleanly wrong, and would we know if it were?
- **Engineering-to-payoff ratio** — effort required vs. what it would
  actually demonstrate if it worked.
- **Significance if fully successful** — not "if it works," but "if it works
  *and* the finding turns out to be true and interesting" — these are
  different bars.
- **Robustness of the idea to the null result** — if the central hypothesis
  fails, is there still a paper/product, or does the whole thing evaporate?

Do not average these into a single fake composite score. State them
separately and let them stay in tension if they're in tension — a real idea
often scores unevenly across dimensions, and smoothing that away is a
dishonesty.

## Venue calibration (the "scale to power" requirement)

After the dimension scores, map the idea to the tier of venue where it would
actually be *competitive*, not the tier the user is hoping for. Use current,
real signal about what those venues expect this year — search if unsure,
because bars move. Structure it as:

1. **Floor tier** — where this would likely get in almost as-is (workshop,
   arXiv-only, minor venue, a solid engineering blog post). Say plainly if the
   floor is "nowhere serious" — that's a valid and common answer.
2. **Realistic target tier** — the best real venue (name it: e.g. a specific
   USENIX/NeurIPS/CCS/Nature-family venue, or "no venue, this is a tool not a
   paper") this becomes competitive at with the amount of additional work
   that's actually plausible for this person to do.
3. **Ceiling tier** — the best venue in the world for this subfield, and
   explicitly state what would have to be true (which risky assumption would
   have to pay off) for the idea to reach it. If the honest answer is "this
   idea structurally cannot reach that ceiling regardless of execution
   quality," say that outright, and say why — e.g. it's a tool paper in a
   venue that only accepts theory, or it's an incremental result in a field
   that already has three stronger papers.
4. **Power calibration note** — one or two sentences situating how
   competitive/selective that realistic-target venue actually is right now
   (acceptance rate, what a "good year" submission looks like there,
   whether the field is currently crowded or under-explored) so the scores
   aren't floating in the abstract. Search for this if not confident.

## Closing move

End with the single most decision-relevant sentence you can write: what would
have to be true, discovered, or built next for this idea's score to move by
20+ points in either direction. This is the part that's actually useful —
everything above it is justification for this one sentence.

## What NOT to do

- Don't pad with encouragement ("but don't give up!") unless the person asked
  for encouragement — it dilutes the signal they explicitly asked for.
- Don't hedge every sentence into mush. State the score, state the reason,
  move on.
- Don't let hostility or profanity in the user's request push the tone into
  meanness toward the user themselves — the harshness is aimed at the idea,
  never at the person. Stay professional and substantive even if they're not.
- Don't re-score the same idea softer just because the user pushes back
  emotionally — but do genuinely update if they supply a real fact you didn't
  have (a paper you missed, a result you didn't know about).
