# The manuscript schema

Pillar 1 writes one file before any slide exists: the manuscript. It is a teaching
document, not an outline. Slides are cut from it later, so if the manuscript teaches,
the slides have something real to carry, and the emptiness that killed the old decks
cannot start.

The manuscript is YAML so the gate can run over it. Every field below exists to satisfy
a principle from `rubric/eighty-principles.yaml`, named in parentheses. The structural
checks in the gate read these fields directly. The judge checks read the prose in them.

## Deck level

```yaml
subject: "Git and GitHub fluency"
audience: "knows how to use a computer and edit files, has never used version control"  # what the reader already owns (1)
spine: "Every git command adds a node to a graph or moves a pointer."   # the one sentence the deck hangs on (75, 33)
map: >                                                                    # where the topic sits, drawn before specifics (10)
  Version control is how a team edits the same files without overwriting each other.
  Git is one version control tool. This deck is the model underneath its commands.
sources:                                                                  # real, reachable, in the ledger (27, 30)
  - {id: progit, title: "Pro Git, 2nd ed.", authors: "Chacon and Straub", license: "CC BY-NC-SA 3.0", url: "https://git-scm.com/book"}
ideas: [ ... ]                                                            # in dependency order (33), difficulty rising (54)
```

## Idea level

Each idea is one unit of teaching. It becomes one or more slides. It never crosses into
a second new idea (60).

```yaml
- id: snapshots
  title: "Git stores snapshots, not differences"
  difficulty: 1                 # rises across the deck, no early cliff (54)
  depends_on: []                # nothing used before it is established (33)
  new_terms: [snapshot, commit] # defined at first use (31), at most one genuinely new idea (60)
  hard: false                   # if true, an intuition pass and a mechanism pass are both required (24, 26)

  # The fixed teaching order (3). Concrete before symbolic (2), meaning before machinery (4).
  analogy: "A row of photographs of your whole project, one per save."
  plain: "A commit is one photograph of every file at that moment, plus a note pointing at the commit before it."
  worked_example:               # a specific case with real values (44), checks shown (45)
    body: "Save three files, commit. Change one, commit again. The second commit reuses the two unchanged files and stores only the one that changed."
    check: "Run git cat-file -p on the second commit and see the parent line and the reused blob hashes."
  figure:                       # a request handed to pillar 2, placed where its claim is made (28, 67)
    need: "a diagram of commits as snapshots over time, each pointing at its parent"
    supports_claim: "a commit is a snapshot plus a parent pointer, not a diff"
    source_hint: progit
  formal: "commit = (tree, parent, author, message), where tree is the snapshot."   # symbol only after meaning (4)

  keep_sentence: "A commit is a snapshot with a pointer to the one before it."       # one line to remember (75)
  caveats: "Git deduplicates unchanged files under the hood, so a snapshot is not a full copy on disk."  # stated plainly (20)
  gain: "The reader can now say what a commit physically is and why history is a chain." # named at section end (58)
  narration: >                                                                        # presenter voice, human (12)
    Do not define version control yet. Ask who has saved a file as report-final-v3.
    That instinct is the whole idea, and git does it properly.
```

## What the gate checks over this

Structural, no model needed:

- Each idea has `analogy`, `plain`, `worked_example`, `figure`, `formal` present and in that order (3).
- No symbol string from `formal` appears in `plain` before it is named (4).
- `depends_on` forms a DAG and every id is used later (33).
- `difficulty` never drops by more than one between consecutive ideas (54).
- Every idea has `keep_sentence`, `gain`, and at most one entry in `new_terms` (75, 58, 60).
- If `hard: true`, both an intuition line and a `mechanism` line exist (24, 26).
- Every `figure` names both a `need` and a `supports_claim`, and its `source_hint` resolves to a real `sources` entry that carries a `url` (27, 28, 30, 67).
- A term in any prose field that is in `new_terms` does not appear in an earlier idea's prose (31).

Judge, a narrow yes or no from a weak model:

- The principles marked `judge` in the rubric, run field by field. Each is one question, so
  the model only answers, it does not design.

Prose, deterministic:

- Every prose field (`analogy`, `plain`, `worked_example.body`, `narration`, ...) is run
  through `slidi/gate/prose_checker.py`. A hard fail sends the manuscript back.

A manuscript that fails any structural or deterministic check is returned to pillar 1 to
rewrite. It does not proceed to slides.
