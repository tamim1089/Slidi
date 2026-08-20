# Git and GitHub fluency: the plan

Written before any slide exists, because choosing a layout before the evidence
is in hand forces the content to fit the decoration.

## Audience and target

Beginners with a terminal and no working model of git. Two to three days of
material. The measurable exit test is at the end of this document: fifteen
things they should be able to do without looking anything up.

## The one idea the deck is built around

**Git is a graph of snapshots, and every command either adds a node or moves a
pointer.** Everything in the syllabus is a special case of that sentence.
Branching moves a pointer. Merging adds a node with two parents. Rebasing
copies nodes onto a different parent. Reset moves a pointer backwards. Revert
adds a node that undoes an earlier one. If the graph model lands in the first
idea, the remaining seven are consequences; if it does not, the rest is a list
of commands to memorise and forget.

This is why the mental model is idea one and not an appendix.

## Evidence

Every figure is from *Pro Git*, second edition, by Scott Chacon and Ben Straub,
CC BY-NC-SA 3.0, taken from the book's own image sources rather than extracted
from a PDF render. 59 figures survived measurement. The download is recorded in
`ledger/downloads.jsonl` with its SHA-256.

Two figures were cropped to the region that carries the claim, because at full
width their lettering fell below half the slide's body size:
`commit-and-tree` lost the three blob boxes on its right, `commits-and-parents`
lost its third commit. Four were dropped for the same reason and could not be
saved by cropping: `small-team-flow`, `git-diff-check`, `data-model-4`,
`perils-of-rebasing-5`.

Nothing in this deck is drawn by hand. Where a concept has a canonical published
figure, that figure is used and cited on the slide it appears on.

## The eight ideas

| # | Idea | Slides | Why it is an idea and not a slide |
|---|---|---|---|
| 1 | Git is a graph of snapshots | 9 | The model everything else is a consequence of |
| 2 | Three places your work lives | 10 | The staging area is the thing beginners cannot see |
| 3 | A branch is a pointer | 9 | Cheap branching only makes sense once this is literal |
| 4 | Joining two lines of work | 14 | Merge and rebase are one question asked twice |
| 5 | When git cannot decide | 6 | Conflicts are a workflow, not an emergency |
| 6 | Reading history | 9 | log, diff and blame are how you debug the past |
| 7 | The recovery toolkit | 11 | Fear of git is fear of losing work |
| 8 | GitHub, fork to merged | 13 | The social protocol on top of the graph |

89 content slides, plus a title and a closing slide: 91 in total. The counts
above are what the plan asked for; the deck came out longer because the
validator refused several slides and the fix was usually to split rather than
to cut.

## The arc inside each idea

Every idea opens on a header slide with a claim, lands on a low-density slide,
builds, and then pays out on a slide showing what the mechanism costs somebody
in practice, placed between 55% and 85% of the way through. The validator
enforces all four.

The reality slides, one per idea:

| Idea | The reality slide |
|---|---|
| 1 | `git cat-file -p HEAD` on a real repository: the model is inspectable |
| 2 | Committing a secret and why `git rm --cached` is not enough |
| 3 | A branch per task for one working week, seven branches, nothing lost |
| 4 | The team rule: rebase before you push, merge after you have pushed |
| 5 | A conflict in a lockfile, and why you resolve it by regenerating |
| 6 | Finding the commit that broke a test with `log -S` and `blame` |
| 7 | Recovering a branch deleted an hour ago with `reflog` |
| 8 | A pull request that fails CI, and the second commit that fixes it |

## Slide by slide

Claim headlines, not topic labels. A headline that could sit on any slide about
any subject has been rewritten.

### Idea 1 · Git is a graph of snapshots (slides 2-10)

| # | Headline | Evidence | Template |
|---|---|---|---|
| 2 | Git stores snapshots, not differences | `snapshots` | SECTION_OPEN_FIGURE |
| 3 | Most version control stores a file plus a list of changes | `deltas` | FIGURE_FULL_NOTE |
| 4 | Git stores what every file looked like, and reuses what did not change | `snapshots` | FIGURE_FULL_NOTE |
| 5 | A commit is a small object that points at a snapshot | `commit-and-tree-crop` | FIGURE_FULL_NOTE |
| 6 | Every commit records its parent, and that is the whole graph | `commits-and-parents-crop` | FIGURE_FULL_NOTE |
| 7 | The graph is directed and has no cycles, so history has an order | `data-model-1` | FIGURE_LEFT |
| 8 | Nothing in the graph is ever edited; commands add nodes and move pointers | `data-model-3` | FIGURE_FULL_NOTE |
| 9 | You can read the objects yourself | `git cat-file` trace | CODE_TRACE |
| 10 | Content addressing means a commit id is a checksum of its content | hash table | TABLE_LEDE |

### Idea 2 · Three places your work lives (slides 11-21)

| # | Headline | Evidence | Template |
|---|---|---|---|
| 11 | A change lives in one of three places, and git commands move it between them | `areas` | SECTION_OPEN_FIGURE |
| 12 | The working tree is the files you can see and edit | `areas` | FIGURE_FULL_NOTE |
| 13 | The staging area is the commit you are composing | `areas` | FIGURE_LEFT |
| 14 | A file is untracked, unmodified, modified, or staged | `lifecycle` | FIGURE_FULL_NOTE |
| 15 | The daily core is six commands | command table | TABLE_FULL |
| 16 | `git status` is the command you run most and read least | status output | CODE_TRACE |
| 17 | `add` does not mean add to the repository, it means add to the next commit | staged vs unstaged | COMPARE_TWO |
| 18 | `fetch` downloads, `pull` downloads and merges | fetch vs pull table | COMPARE_TWO |
| 19 | A secret committed once is committed forever | `.gitignore` example | APPLICATION |
| 20 | `.gitignore` is what you decided not to keep | ignore patterns | TABLE_LEDE |
| 21 | Commit messages are written for the person who runs `git log` in a year | message anatomy | PROSE_SINGLE |

### Idea 3 · A branch is a pointer (slides 22-30)

| # | Headline | Evidence | Template |
|---|---|---|---|
| 22 | A branch is a file containing forty hexadecimal characters | `branch-and-history` | SECTION_OPEN_FIGURE |
| 23 | Creating a branch writes one small file, which is why it is instant | `two-branches` | FIGURE_LEFT |
| 24 | HEAD is a pointer to the branch you are on | `head-to-master` | FIGURE_FULL_NOTE |
| 25 | Committing moves the branch pointer forward, not the history | `advance-master` | FIGURE_LEFT |
| 26 | Checking out moves HEAD and rewrites your working tree | `head-to-testing` | FIGURE_FULL_NOTE |
| 27 | Two branches diverge when both advance from a shared commit | `advance-testing` | FIGURE_FULL_NOTE |
| 28 | `switch` and `restore` split what `checkout` used to do | command comparison | COMPARE_TWO |
| 29 | One branch per task, for a week | seven branches | APPLICATION |
| 30 | A topic branch is short-lived on purpose | `topic-branches-1` | FIGURE_LEFT |

### Idea 4 · Joining two lines of work (slides 31-45)

| # | Headline | Evidence | Template |
|---|---|---|---|
| 31 | There are two ways to combine branches and they differ in what history says afterwards | `basic-merging-1` | SECTION_OPEN_FIGURE |
| 32 | Start with one branch and a bug to fix | `basic-branching-1` | FIGURE_LEFT |
| 33 | Branch, and both pointers sit on the same commit | `basic-branching-2` | FIGURE_LEFT |
| 34 | Work on the branch and it moves ahead | `basic-branching-3` | FIGURE_LEFT |
| 35 | A second branch from the same point makes the history diverge | `basic-branching-4` | FIGURE_FULL_NOTE |
| 36 | Now the two branches have different commits | `basic-branching-5` | FIGURE_FULL_NOTE |
| 37 | A fast-forward is not a merge, it is a pointer move | `basic-branching-6` | FIGURE_FULL_NOTE |
| 38 | A real merge makes a commit with two parents | `basic-merging-2` | FIGURE_FULL_NOTE |
| 39 | Rebase replays your commits onto a different base | `basic-rebase-1` | FIGURE_LEFT |
| 40 | The replayed commits are copies with new identities | `basic-rebase-3` | FIGURE_FULL_NOTE |
| 41 | The result is linear, and the original commits are still there until garbage collection | `basic-rebase-4` | FIGURE_FULL_NOTE |
| 42 | Rebasing published commits gives everyone else duplicate history | `perils-of-rebasing-3` | FIGURE_FULL_NOTE |
| 43 | Rebase before you push, merge after you have pushed | rule table | APPLICATION |
| 44 | Merge keeps the shape of what happened; rebase keeps the shape you wish had happened | side by side | COMPARE_TWO |
| 45 | Your team's answer is a policy, not a preference | `integration-manager` | FIGURE_FULL_NOTE |

### Idea 5 · When git cannot decide (slides 46-51)

| # | Headline | Evidence | Template |
|---|---|---|---|
| 46 | A conflict is git refusing to guess | conflict markers | SECTION_OPEN |
| 47 | The markers show you both versions and where they came from | marker anatomy | CODE_FULL |
| 48 | Resolving is editing the file until it is what you want, then adding it | resolution trace | CODE_TRACE |
| 49 | `git status` tells you exactly which files are unresolved | status output | CODE_TRACE |
| 50 | A conflicted lockfile is regenerated, not edited | lockfile case | APPLICATION |
| 51 | `git merge --abort` puts everything back | abort trace | CODE_TRACE |

### Idea 6 · Reading history (slides 52-60)

| # | Headline | Evidence | Template |
|---|---|---|---|
| 52 | History is only useful if you can question it | `double-dot` | SECTION_OPEN |
| 53 | `log --oneline --graph --all --decorate` draws the graph in the terminal | log output | CODE_FULL |
| 54 | The four flags each answer a different question | flag table | TABLE_LEDE |
| 55 | `diff` shows what you have not staged yet | unstaged diff | CODE_TRACE |
| 56 | `diff --staged` shows what the next commit will contain | staged diff | CODE_TRACE |
| 57 | `diff HEAD~3` compares against a point in the past | range diff | CODE_TRACE |
| 58 | Two dots and three dots ask different questions | `double-dot` | FIGURE_FULL_NOTE |
| 59 | `blame` gives every line an author, a date and a commit | blame output | CODE_FULL |
| 60 | Finding the commit that broke a test | `log -S` walkthrough | APPLICATION |

### Idea 7 · The recovery toolkit (slides 61-71)

| # | Headline | Evidence | Template |
|---|---|---|---|
| 61 | Almost nothing in git is actually lost | `reset-start` | SECTION_OPEN |
| 62 | `stash` puts your uncommitted work somewhere safe | stash trace | CODE_TRACE |
| 63 | `cherry-pick` copies one commit onto the branch you are on | pick trace | CODE_TRACE |
| 64 | `reset` moves a pointer, and the flag decides how much else moves with it | `reset-start` | FIGURE_FULL_NOTE |
| 65 | `--soft` moves the branch and leaves everything staged | `reset-soft` | FIGURE_FULL_NOTE |
| 66 | `--mixed` also clears the staging area | `reset-mixed` | FIGURE_FULL_NOTE |
| 67 | `--hard` also overwrites your working tree, and that is the one that loses work | `reset-hard` | FIGURE_FULL_NOTE |
| 68 | `revert` adds a commit that undoes an earlier one, and never rewrites | `undomerge-revert` | FIGURE_FULL_NOTE |
| 69 | Reset for local mistakes, revert for published ones | decision table | COMPARE_TWO |
| 70 | `reflog` remembers where HEAD has been, even for deleted branches | reflog output | APPLICATION |
| 71 | The three commands in order of danger | danger table | TABLE_LEDE |

### Idea 8 · GitHub, fork to merged (slides 72-84)

| # | Headline | Evidence | Template |
|---|---|---|---|
| 72 | GitHub adds a social protocol on top of the graph | `distributed` | SECTION_OPEN_FIGURE |
| 73 | Centralised and distributed describe who can push where | `centralized` | FIGURE_LEFT |
| 74 | A remote is a name for somebody else's copy | `remote-branches-1` | FIGURE_FULL_NOTE |
| 75 | `origin/main` is your last known position of their branch, not theirs | `remote-branches-2` | FIGURE_FULL_NOTE |
| 76 | Fetching updates the remote-tracking branch and touches nothing else | `remote-branches-3` | FIGURE_FULL_NOTE |
| 77 | A fork is a copy on the server that you can push to | `forkbutton` | FIGURE_LEFT |
| 78 | The seven steps, once | flow table | TABLE_FULL |
| 79 | A pull request is a request to merge a branch, with a conversation attached | `blink-02-pr` | FIGURE_FULL_NOTE |
| 80 | Review happens on the diff, line by line | `blink-03-pull-request-open` | FIGURE_FULL_NOTE |
| 81 | A failing check is normal and is fixed with another commit | `pr-01-fail` | FIGURE_FULL_NOTE |
| 82 | The same pull request updates itself when you push again | `pr-02-merge-fix` | APPLICATION_FIGURE |
| 83 | Squash, merge, or rebase: three buttons, three histories | merge buttons | COMPARE_TWO |
| 84 | Push five small repositories this week | practice plan | APPLICATION |

## The exit test

By the end, without looking anything up:

1. Draw the commit graph of a repository after two branches and a merge.
2. Explain what a branch is in one sentence, correctly.
3. Stage part of your changes and commit only those.
4. Say what `git status` is telling you, every line of it.
5. Create a branch, switch to it, and switch back.
6. Merge a branch and say whether it fast-forwarded, and why.
7. Rebase a local branch onto an updated main.
8. Say why you would not rebase a branch you have already pushed.
9. Resolve a conflict, from marker to commit, without asking for help.
10. Read `git log --oneline --graph --all --decorate` out loud.
11. Say the difference between `diff`, `diff --staged` and `diff HEAD~3`.
12. Find who last changed a line and in which commit.
13. Choose between `reset` and `revert` and justify it.
14. Recover a branch you deleted by mistake.
15. Open a pull request, respond to a review, and get it merged.

## What this deck refuses to do

No agenda slide. No key-takeaways slide. No slide that is only a question. No
three-bullet lists. No cheat-sheet wall of commands: a command appears when the
graph it manipulates has been drawn, and not before. No diagram drawn by hand
where a published one exists. No colour used for decoration.


## What the validator still reports, and why it was accepted

Zero errors. Thirty-six warnings, all of them decisions rather than defects, and
recorded here because an accepted warning that is not written down reads as an
oversight later.

**Five runs of eight or more consecutive dense slides.** The rule wants a relief
slide roughly every seven. This is a two-day hands-on course rather than a
conference talk, and the relief in practice is people typing at their own
terminals between sections. Four genuine relief slides were added where a
sourced quotation carried its own weight; padding the rest with decoration would
have been worse than the warning.

**Four runs of four consecutive FIGURE_FULL slides.** The rule wants the
evidence to vary. It cannot here: Pro Git's figures are wide, and a wide figure
in a side-by-side slot renders too small for its own lettering to clear the
floor. The choice was a repeated layout or an illegible one.

**Twenty-seven dead-space warnings.** The fill measure wants about two thirds of
the boxed area occupied. A ten-line shell trace in a box sized for eighteen
lines does not fill it, and lengthening the trace to fill the box would be
padding. These were checked by eye in the render rather than by the number.

## What was verified, and how

The deck was exported to PDF, rasterised at 110 dpi, and every page was checked
mechanically for content painted into the outer six pixels of the canvas, which
is what overflow looks like once it has escaped its box. No page fails. A sample
across every template type was read individually. `slidi_slop.py` reports zero
hits on the slide source, this plan, and the build script.

Four framework bugs were found by looking at the render rather than by reading
the code, and all four are now fixed with tests: code blocks emitted markdown
fences inside raw HTML, blank lines inside those fences tore a slide in half,
angle brackets in prose were parsed as tags and killed two slide components
outright, and every mixed content slot was being vertically centred so that
paired columns started at different heights.


## Status: this deck does not currently pass its own validator

After the emptiness rule was tightened, 36 of these 91 slides are rejected for
filling under 58% of their boxed area, with a mean fill in the forties. That is
not a regression in the rule. It is the rule finally measuring the thing the
deck was criticised for, and agreeing.

The cause is recorded plainly: this deck was built without a design document.
The prose was written inside `build.py` between validator errors, which produced
slides that clear a constraint and say very little. Three templates were also
sized for eighteen lines of text where a slide holds six, and have been
tightened; that accounts for two of the thirty-six.

The remaining thirty-four need content, not geometry. The fix is a rebuild from
a proper `MANUSCRIPT.md`, two paragraphs per slide, with figures gathered from
several hundred candidates across five or six kinds of source rather than
fifty-five taken out of one book. Padding the existing slides to clear the
threshold would be exactly the failure the threshold exists to catch.
