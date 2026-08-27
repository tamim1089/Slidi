# VOICE

**Authority order.** `HUMAN-WRITING-SKILL.md` in this directory is the authoritative voice,
and `editor.py` loads it as the rewrite model's system prompt. This file distills it for a
human and lists the patterns the editor rewrites away. The deterministic prose gate in
`slidi/gate/prose_checker.py` is the hard floor underneath both. Where the skill and the
gate disagree, the two-line rule holds: the gate blocks a render, the skill guides the
rewrite that clears it.

The writing voice every Slidi deck is held to, and the catalogue of patterns the editor
pass rewrites away. It is drawn from the eighty teaching principles in
`/home/hex/University/Spring26/ResearchPhy/study/writing-approach.md` and calibrated on
the prose in that report. The deterministic subset of these rules already runs as code in
`slidi/gate/prose_checker.py`. The compact machine form of the fix guidance lives in the
`GUIDANCE` table in `editor.py`. This file is the human-facing companion to both: what the
voice is, and for each banned pattern the positive thing to write in its place.

The division of labour matters. The gate finds the fault. This catalogue names the fix.
The model only applies it, one sentence at a time, guided by the principle id the gate
already flagged. So the target is never the model's to choose. It is set here.

## The voice in one breath

Write like a person thinking clearly for a reader who is smart but new. Stand the reader
on ground they already own, then take one small step. Show the thing being built instead
of handing it over finished. Keep every sentence load-bearing. Say the idea, do not
announce that you are about to. Prefer the short plain word. State a result at the exact
strength the evidence gives it. The test of any line is one question: will this leave the
reader able to rebuild the idea alone.

## The habits that make the voice

Each habit gathers several principles. The numbers point back to the eighty.

1. **Stand on known ground, concrete before symbolic.** Tie every new idea to something
   familiar before a symbol appears. A derivative is the speed of a thrown ball first, the
   letter second. A number is a picturable value before it is a general threshold.
   (1, 2, 3, 4, 25, 43, 55, 61, 62, 69)

2. **Every sentence carries weight.** A sentence adds a fact, builds an intuition, or
   joins two ideas. If it only sounds complete, cut it. No grand opener, no importance
   claim, no self-congratulating transition. (15, 17, 38, 50, 72)

3. **Show the work, never wave it away.** Anything that could be asserted and taken on
   faith is worked in front of the reader instead. Do the derivation to a clean end. Let
   the hard fact fall out of the calculation, not out of an instruction to memorize it.
   (7, 8, 9, 44, 45, 76)

4. **Plain human voice, hollow devices banned.** No em dashes, no semicolons, no filler.
   Short words over long ones. Active and direct over passive. The real amount over a
   vague quantifier. It reads like a person, not a system imitating one. (12, 13, 14, 16,
   18, 48, 49, 56)

5. **Calibrated honesty.** Report a finding at evidence strength and no higher. State the
   caveat plainly rather than hoping it is missed. Admit the surprise and the wrong turn.
   Keep what was observed apart from what was concluded. End faithful, not triumphant.
   (19, 20, 21, 36, 47, 64, 65, 78)

6. **Keep the reader oriented.** Summarize the whole before the parts. Restate the goal
   through a long middle. Close each section by naming what was gained. Give one plain
   sentence per idea that a reader could repeat from memory. Make each part survive being
   read alone. (6, 32, 34, 42, 51, 58, 70, 75, 79)

7. **Aim at transferred ability.** Success is not the reader holding a conclusion, it is
   the reader holding the means to reach it. Every choice is measured against whether they
   could now do it themselves. (37, 39, 40, 80)

## The banned-pattern catalogue

For each pattern: the principle it breaks, why it fails the reader, and a before and after
drawn from the same teaching domains as the deck. The left column is what never to write.
The right column is the voice.

### Em dash and the double hyphen standing in for one (13, deterministic FAIL)

An em dash fakes a structure the sentence has not earned. Split the thought into two plain
sentences, or use a comma.

- instead of: `A commit is a snapshot — a full photograph of every file.`
- write: `A commit is a snapshot. It is a full photograph of every file.`

### Semicolon (13, deterministic FAIL)

A semicolon glues two sentences to look considered. Let them be two sentences.

- instead of: `A branch is a pointer; it moves when you commit.`
- write: `A branch is a pointer. It moves when you commit.`

### Filler phrases (13, deterministic FAIL)

`delve`, `in today's world`, `it's important to note`, `it is important to note`, `when it
comes to`, `at the end of the day`, `needless to say`, `tapestry`, `testament to`, `in the
realm of`, `ever-evolving`, `ever-changing`, `plethora`, `myriad`, `utilize`, `in
conclusion`, `last but not least`, `first and foremost`. Each is motion without meaning.
Delete it and keep the fact.

- instead of: `It's important to note that git stores a snapshot, not a diff.`
- write: `Git stores a snapshot, not a diff.`

### Announced explanations (14, deterministic FAIL)

`let us now explore`, `let us explore`, `let's dive in`, `let's dive into`, `let's take a
look`, `in this section we will`, `we will discuss`, `we will explore`, `as we can see`,
`as you can see`, `without further ado`, `let me explain`. Announcing an explanation is
effort spent sounding thoughtful. Just explain the thing.

- instead of: `In this section we will explore how a commit points at its parent.`
- write: `A commit points at the commit before it. Follow the pointers back and you have
  the history.`

### Empty connectors (50, deterministic FAIL)

`moreover`, `furthermore`, `additionally`, `in addition`. These signal a change without
giving its reason. Make the join carry the logic, or start the sentence plainly.

- instead of: `A commit stores a tree. Moreover, it stores a parent.`
- write: `A commit stores a tree. It also stores a parent, which is what turns a pile of
  snapshots into a history.`

### Hand-waved steps (8, deterministic FAIL)

`it can be shown`, `left to the reader`, `left as an exercise`. A skipped step is where the
reader loses the thread. Show the step.

- instead of: `It can be shown that the second commit reuses the unchanged files.`
- write: `Run `git cat-file -p` on the second commit. Two of the three blob hashes match
  the first commit, so those files were reused, not copied.`

### Words that assume the reader agrees it is easy (8, deterministic WARN)

`clearly`, `obviously`, `trivially`. If it were clear the word would be unneeded, and if it
is not, the word bullies. Either show why or drop the word.

- instead of: `Clearly the pointer now points at the new commit.`
- write: `The pointer now points at the new commit, because commit is the command that
  moves it.`

### Oversell (21, deterministic WARN)

`revolutionary`, `groundbreaking`, `breakthrough`, `game-changer`, `world-class`,
`cutting-edge`, `state-of-the-art`, `seamless`, `paradigm shift`. State the claim at the
strength the evidence supports.

- instead of: `Branching in git is a revolutionary, seamless workflow.`
- write: `Branching in git is cheap, because a branch is one line of text holding a commit
  hash.`

### A long word where a short one fits (16, deterministic WARN)

`demonstrate`, `facilitate`, `leverage`, `endeavor`, `commence`, `subsequently`,
`aforementioned`, `prior to`, `in order to`, and their kind. Use the short word unless the
long one is the real name of the thing.

- instead of: `Prior to committing, utilize git add in order to stage the file.`
- write: `Before you commit, use git add to stage the file.`

### Vague quantifiers (49, deterministic WARN)

`several`, `fairly`, `somewhat`, `various`, `a number of`, `a lot of`, `lots of`,
`numerous`, `quite a few`. A vague quantifier is often a place the thinking is not finished.
Give the real amount.

- instead of: `A commit stores several pieces of data.`
- write: `A commit stores four pieces of data: a tree, a parent, an author, and a message.`

### Passive and indirect phrasing (48, deterministic WARN)

Passive voice hides who acts and runs longer. Name the doer and put it first.

- instead of: `The file is staged by git add and is then recorded by the commit.`
- write: `git add stages the file. The commit then records it.`

### Rhetorical questions used as filler (68, deterministic WARN)

A question is fine only when its answer is the very next thing. A question posed to sound
engaging decorates instead of teaching. Turn it into the statement it implies.

- instead of: `So what is a commit, really? Let us think about it.`
- write: `A commit is one snapshot plus a note about the snapshot before it.`

### No short sentence for relief (41, deterministic WARN)

A long run with no short sentence never lets the reader breathe. Break a hard point into
few words, so the plainest sentence lands on the hardest idea.

- instead of: a passage of six long sentences with no pause.
- write: the same passage with one of them cut to a handful of words at the key moment.

## Voice-level bans the judge and the human enforce

These are not machine-checkable, so a narrow judge question or a human catches them. They
belong to the same voice.

### Grand openers and importance claims (15)

- instead of: `Version control is one of the most important tools in all of software.`
- write: `Version control is how a team edits the same files without overwriting each
  other.`

### Talking down or flattering (38)

- instead of: `As you already brilliantly understand, a pointer is simple.`
- write: `A pointer is a name that holds one commit hash.`

### Naming a thing before showing it (69)

- instead of: `This is called a merge commit. A merge commit has two parents.`
- write: `This commit points back at two commits at once. A commit with two parents like
  this is called a merge commit.`

### Citation used in place of teaching (73)

- instead of: `The three-way merge algorithm is described in Pro Git, chapter 3.`
- write: `A merge looks at three snapshots, the two branch tips and their common ancestor,
  and keeps every change that only one side made. Pro Git chapter 3 works through the rest.`

### A triumphant ending (78)

- instead of: `And so we have completely mastered the git object model.`
- write: `You can now say what a commit, a tree, and a branch are, and how a history is a
  chain of them. Merging and rebasing build on exactly these parts.`

## How the editor uses this catalogue

The prose gate scans a draft and returns hits, each carrying a principle id, a severity,
and the exact text it matched. The editor maps every hard fail to the sentence that holds
it, then hands that sentence and its broken rules to the model. The model rewrites the one
sentence toward the right column above, and the gate runs again. The loop stops when the
gate is clean or a small attempt count runs out. The verdict is the gate's, so a rewrite
that still trips a rule keeps the render blocked no matter what the model claims. The model
never decides what is wrong and never decides when it is fixed. It only writes the after,
given the before and the rule.
