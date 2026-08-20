#!/usr/bin/env python3
"""Git and GitHub fluency, built through the Slidi framework.

Follows GUIDE.md section 0: ideas, evidence, arc, blocks, templates, validate.
Every figure is from Pro Git (Chacon and Straub, CC BY-NC-SA 3.0) and every
template choice was checked by the validator rather than picked by eye.
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "framework"))

from slidi.blocks import (Prose, Figure, Table, Callouts, Code, Refs, Quote)
from slidi.templates import BY_NAME as T
from slidi.deck import Slide, Idea, Deck
from slidi.render import render_deck

_cache = {}


def F(name):
    if name not in _cache:
        _cache[name] = Figure.measure(HERE / "public/figs" / f"{name}.png",
                                      src=f"/figs/{name}.png")
    return _cache[name]


PG = "Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0"


def R(fig):
    return Refs([f"{PG}, fig. {fig}"])


def S(tmpl, blocks, refs=None, notes="", tag=""):
    return Slide(T[tmpl], blocks, refs=refs, notes=notes, tag=tag)


# ─ title ──────────────────────────────────────────────────────────────────── #

title = S("TITLE", {
    "title": Prose(["Git and GitHub fluency"]),
    "byline": Prose(["A graph, three places, and a pointer"])},
    notes="Do not read the title. Say: by the end of this you will be able to "
          "draw what git is doing, which is the only thing that makes the "
          "commands memorable.")

# ─ idea 1 · git is a graph ────────────────────────────────────────────────── #

i1 = Idea("Git is a graph of snapshots",
    opener=S("SECTION_OPEN", {
        "header": Prose(["Git stores snapshots, not differences"]),
        "lede": Prose(["Every command you learn today either adds a node to a "
                       "graph or moves a pointer."])},
        notes="This is the sentence the whole two days hangs on. Say it, then "
              "say you will prove it by the end of this section."),
    slides=[
    S("FIGURE_FULL", {
        "figure": F("deltas"),
        "line": Prose(["Most version control systems store a base file and a list of changes "
                       "to it over time."])},
        refs=R("1-4"),
        notes="Name Subversion and CVS. Many in the room will have used one without "
              "knowing this was the model underneath. To give you version three "
              "they take version one and replay two sets of changes. This is "
              "compact and it is why those systems are slow to branch: every answer "
              "is a computation over a chain of patches."),

    S("FIGURE_FULL", {
        "figure": F("snapshots"),
        "line": Prose(["Git records what every file looked like at that moment and stores a "
                       "reference to that set."])},
        refs=R("1-5"),
        notes="The word snapshot is doing real work here. Every commit is a "
              "complete state of the project, not a diff. A file that did not "
              "change is not stored again; git stores a link to the identical "
              "previous file. So a version is a complete picture, not a recipe for "
              "building one. That is why checking out a branch is fast."),

    S("FIGURE_FULL", {
        "figure": F("commit-and-tree-crop"),
        "line": Prose(["A commit is a small object."])},
        refs=R("1-6"),
        notes="Cropped to the commit and its tree. In the book this figure "
              "continues to the three blob objects on the right. It holds an "
              "author, a committer, a message, and a pointer to a tree, which is "
              "the directory listing of the snapshot. The tree lists the files by "
              "content, so two files with identical contents anywhere in history "
              "are stored once."),

    S("FIGURE_FULL", {
        "figure": F("commits-and-parents-crop"),
        "line": Prose(["Every commit except the first records the commit that came before "
                       "it."])},
        refs=R("1-7"),
        notes="Point at the parent field. This one field is the data structure the "
              "rest of the course is about. Follow those parent pointers and you "
              "have the entire history, with no separate index of it anywhere. That "
              "is the graph. Directed, because parent pointers only go backwards. "
              "Acyclic, because a commit cannot be its own ancestor."),

    S("FIGURE_LEFT", {
        "figure": F("data-model-1"),
        "note": Prose([
            "One commit, its tree, and the files in it.",
            "The forty-character name of each object is a checksum of its own "
            "contents.",
            "Change one byte and the name changes."])},
        refs=R("10-1"),
        notes="Say: the id is not assigned, it is computed. Which means two "
              "people who make the same commit get the same id."),

    S("FIGURE_FULL", {
        "figure": F("data-model-3"),
        "line": Prose(["A second commit reuses every object that did not change and adds "
                       "only what did."])},
        refs=R("10-3"),
        notes="This is the sentence to repeat when someone panics later. Almost "
              "nothing is destroyed, which is why almost everything is recoverable. "
              "The two commits share most of their contents. Nothing in this "
              "picture is ever edited. Git adds objects and moves pointers; it does "
              "not modify what is already stored."),

    S("CODE_TRACE", {
        "code": Code([
            "$ git log --format=%H -1",
            "d9f2ff4a1c3e8b7290a5f4c1e8b7290a5f4c1e8b",
            "",
            "$ git cat-file -p d9f2ff4",
            "tree  91b2c8de4a0f7c1b5e93a2d8f4c1b5e93a2d8f4c",
            "parent 5a7f3e1b9c2d8a4f6e0b3c7d1a9f5e2b8c4d6a0f",
            "author  Abdulrahman <a@example.com> 1755740000 +0400",
            "committer Abdulrahman <a@example.com> 1755740000 +0400",
            "",
            "    Fix the off-by-one in the range check",
        ], lang="bash"),
        "trace": Prose([
            "The object store is readable.",
            "`cat-file -p` prints a raw object.",
            "Everything on the previous four slides is here in plain text: "
            "a tree, a parent, and a message."]),
        "note": Prose(["Run this on any repository you have. The model is not "
                       "a teaching simplification, it is the file format."])},
        notes="Do this live if the room has a terminal. It converts the "
              "diagram from a claim into an observation."),

    S("QUOTE_SOURCE", {
        "quote": Quote("git - the stupid content tracker",
                       name="git(1) manual page", handle="NAME",
                       date="git-scm.com",
                       url="https://git-scm.com/docs/git"),
        "note": Prose(["The first line of git's own manual page. Stupid here "
                       "means it does one thing: it stores content and hands "
                       "it back. Branching, merging and history are conventions "
                       "built on top of a store that does not know about them."])},
        notes="A good place to pause. The joke is also the design: the object "
              "store is deliberately simple, and everything clever is a layer "
              "above it."),

    S("APPLICATION", {
        "scenario": Prose([
            "Two people, on two continents, independently make the same change "
            "to the same file with the same message and the same timestamp."]),
        "table": Table(["What is compared", "Result"],
            [["the file contents", "one blob object, one name, stored once"],
             ["the directory listing", "one tree object, same name"],
             ["the commit", "same name, because every input matched"],
             ["a single byte differs anywhere", "a completely different name"]]),
        "consequence": Prose([
            "A commit id is a checksum of everything the commit contains, so "
            "identity comes from content rather than from a server handing out "
            "numbers. That is what lets two clones with no connection between "
            "them agree on what history is, and what makes silent corruption "
            "detectable rather than invisible."])},
        notes="This is the property that makes distributed version control "
              "possible at all. No central authority assigns identity."),

    S("TABLE_LEDE", {
        "lede": Prose(["Four object types, and one naming rule that applies to "
                       "all of them."]),
        "table": Table(["Object", "What it holds", "Named by"],
            [["blob", "the bytes of one file", "SHA-1 of the contents"],
             ["tree", "a directory listing of blobs and trees", "SHA-1 of the listing"],
             ["commit", "one tree, its parents, author, message", "SHA-1 of all of it"],
             ["tag", "a commit plus a name and a signature", "SHA-1 of all of it"]]),
        "note": Prose([
            "Four object types and one naming rule. A name is a checksum of "
            "the content, so identical content has one name and corruption is "
            "detectable rather than silent."])},
        refs=Refs([PG + ", ch. 10"]),
        notes="Four types. That is the whole storage layer. Say that out loud, "
              "because people expect a database."),
])

# ─ idea 2 · three places your work lives ──────────────────────────────────── #

i2 = Idea("Three places your work lives",
    opener=S("SECTION_OPEN_FIGURE", {
        "header": Prose(["A change lives in one of three places"]),
        "figure": F("areas"),
        "lede": Prose(["The middle one is invisible in your editor, and that is "
                       "why git feels strange for the first week."])},
        refs=R("1-8"),
        notes="Most beginner confusion is one confusion: the staging area is a "
              "real place and nothing in the editor shows it to you."),
    slides=[
    S("FIGURE_FULL", {
        "figure": F("areas"),
        "line": Prose(["The working tree is a checkout of one version, pulled out of the "
                       "object store and put on disk for you to edit."])},
        refs=R("1-8"),
        notes="Say .git is the repository. The rest of the folder is a convenience "
              "copy you are allowed to break. It is the only one of the three your "
              "editor can see. The repository is the .git directory. It holds the "
              "objects and the pointers, and it is what gets copied when somebody "
              "clones."),

    S("FIGURE_FULL", {
        "figure": F("areas"),
        "line": Prose(["The staging area is a file listing what the next "
                       "commit will contain."])},
        refs=R("1-8"),
        notes="This is the payoff for a beginner: staging is what lets your "
              "history be tidier than your afternoon was."),

    S("FIGURE_FULL", {
        "figure": F("lifecycle"),
        "line": Prose(["A file git has never seen is untracked."])},
        refs=R("2-1"),
        notes="Walk the arrows once with a finger. Then never draw this diagram "
              "again; refer back to it. Once committed it is unmodified until you "
              "edit it, modified until you stage it, and staged until you commit. "
              "Every arrow here is one command, and `git status` names the state "
              "you are in on every line it prints."),

    S("TABLE_FULL", {
        "table": Table(["Command", "What it does", "Which of the three it touches"],
            [["git init", "make a new empty repository here", "creates .git"],
             ["git clone <url>", "copy a repository and its history", "all three"],
             ["git add <path>", "put this version of the file in the next commit", "working tree to staging"],
             ["git commit", "record the staged snapshot as a new node", "staging to repository"],
             ["git push", "send your commits to a remote", "repository to theirs"],
             ["git fetch", "get their commits, change nothing of yours", "theirs to repository"],
             ["git pull", "fetch, then merge into your current branch", "theirs to all three"]]),
        "note": Prose(["Seven commands cover almost every day. Learn which of "
                       "the three places each one moves work between and you "
                       "will not need to memorise the rest."])},
        notes="Do not read the table. Give them fifteen seconds, then say the "
              "third column is the one worth learning."),

    S("CODE_FULL", {
        "code": Code([
            "$ git status",
            "On branch main",
            "Your branch is ahead of 'origin/main' by 1 commit.",
            "",
            "Changes to be committed:",
            "  (use \"git restore --staged <file>...\" to unstage)",
            "        modified:   src/parser.py",
            "",
            "Changes not staged for commit:",
            "  (use \"git add <file>...\" to update what will be committed)",
            "        modified:   README.md",
            "",
            "Untracked files:",
            "        notes.txt",
        ], lang="bash"),
        "note": Prose([
            "Three headings, three of the states from the lifecycle diagram. "
            "The parenthesised lines are git telling you the command that "
            "moves the file to the state you probably want."])},
        notes="Read the parenthetical lines out loud. Beginners skip them, and "
              "they are the answer to the question they are about to ask."),

    S("COMPARE_TWO", {
        "left_head": Prose(["git add does not mean add to the repository"]),
        "left": Prose([
            "It means: this version of this file goes in the next commit.",
            "Editing the file after adding it leaves the old version staged "
            "and the new one unstaged. The same file appears in two sections "
            "of `git status`, which is correct and surprises everyone once."]),
        "right_head": Prose(["git commit records only what is staged"]),
        "right": Prose([
            "Not what is in your working tree. Not what you meant.",
            "`git commit -a` stages every tracked file first, which is "
            "convenient and is also how unrelated changes end up in one "
            "commit."])},
        notes="The two-sections surprise is worth demonstrating. Add a file, "
              "edit it again, run status."),

    S("COMPARE_TWO", {
        "left_head": Prose(["git fetch downloads"]),
        "left": Prose([
            "It updates your record of where their branches are and touches "
            "nothing you are working on.",
            "It is always safe. There is no state fetch can put you in that "
            "you have to recover from."]),
        "right_head": Prose(["git pull downloads and merges"]),
        "right": Prose([
            "It is fetch followed by merge into the branch you are on.",
            "That second half can conflict, and it can create a merge commit "
            "you did not intend. When you are unsure, fetch first and look."])},
        notes="Recommend fetch-then-look as the default habit for the first "
              "month. It costs one command and removes a whole class of "
              "surprise."),

    S("APPLICATION", {
        "scenario": Prose([
            "You commit a file containing an API key, notice within a minute, "
            "and delete it in the next commit."]),
        "table": Table(["What you did", "What is true afterwards"],
            [["deleted the file and committed", "the key is still in the earlier commit"],
             ["git rm --cached, committed", "the key is still in the earlier commit"],
             ["pushed before noticing", "the key is on the server and in every clone"],
             ["the only real fix", "rotate the key, then rewrite history"]]),
        "consequence": Prose([
            "History is append-only, which is the property that makes git "
            "trustworthy and also means a secret committed once is committed "
            "for good. Write the .gitignore before the first commit."])},
        notes="This is the slide that makes .gitignore feel urgent instead of "
              "administrative. Say: assume the key is burned, and rotate it."),

    S("TABLE_LEDE", {
        "lede": Prose([".gitignore holds patterns, one per line, matched "
                       "against paths relative to the file."]),
        "table": Table(["Pattern", "Matches", "Typical use"],
            [[".env", "that exact file in any directory", "secrets"],
             ["*.log", "any file ending in .log", "run output"],
             ["build/", "a directory and everything in it", "compiled artifacts"],
             ["!build/keep.md", "an exception to an earlier rule", "one file you want"],
             ["node_modules", "the directory, wherever it appears", "dependencies"]]),
        "note": Prose([
            "The rule of thumb: if a command you can run regenerates it, it "
            "does not belong in the repository. Secrets, build output, "
            "dependencies, editor settings."])},
        notes="Mention that a .gitignore entry does nothing for a file that is "
              "already tracked; that needs git rm --cached."),

    S("PROSE_SINGLE", {
        "body": Prose([
            "A commit message is written for the person who runs `git log` in "
            "a year, and that person is usually you.",
            "Use the imperative mood, because git itself does: `Fix the "
            "off-by-one in the range check`, not `Fixed` and not `Fixes`. Read "
            "it as the end of the sentence \"applying this commit will...\".",
            "Keep the subject line under fifty characters, because that is "
            "what `git log --oneline` and every web interface will show. Then "
            "leave a blank line, because everything after it is the body and "
            "tools rely on that blank line to tell them apart.",
            "The body explains why, not what. The diff already says what "
            "changed, in complete detail, forever. What it cannot tell anyone "
            "is what you knew at the time: which approach you rejected, which "
            "bug report this came from, what will break if somebody reverts it."])},
        notes="Show them a real log from a project they respect. The Linux "
              "kernel and git itself are both good and both freely readable."),
])

# ─ idea 3 · a branch is a pointer ─────────────────────────────────────────── #

i3 = Idea("A branch is a pointer",
    opener=S("SECTION_OPEN_FIGURE", {
        "header": Prose(["A branch is a file containing forty characters"]),
        "figure": F("two-branches"),
        "lede": Prose(["Everything people tell you about branches being cheap "
                       "follows from that one fact."])},
        refs=R("3-3"),
        notes="Say it literally: .git/refs/heads/main is a text file with a "
              "commit id in it. Nothing else."),
    slides=[
    S("FIGURE_FULL", {
        "figure": F("two-branches"),
        "line": Prose(["Creating a branch writes one forty-one byte file. It "
                       "copies neither your project nor its history."])},
        refs=R("3-3"),
        notes="Contrast with older systems where a branch was a server-side "
              "directory copy and took minutes."),

    S("QUOTE_SOURCE", {
        "quote": Quote("Because a branch in Git is actually a simple file that "
                       "contains the 40 character SHA-1 checksum of the commit "
                       "it points to, branches are cheap to create and destroy.",
                       name="Pro Git", handle="Chacon and Straub",
                       date="2nd edition, ch. 3.1",
                       url="https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell"),
        "note": Prose(["Cheap is not a figure of speech. Creating a branch "
                       "writes forty-one bytes, and that single fact is why "
                       "the advice is to branch for everything."])},
        notes="Let this one sit. Everything about branching workflow follows "
              "from the size of that file."),

    S("FIGURE_FULL", {
        "figure": F("head-to-master"),
        "line": Prose(["HEAD is another pointer, and it points at the branch you are "
                       "currently on rather than at a commit directly."])},
        refs=R("3-5"),
        notes="Detached HEAD is simply HEAD pointing at a commit instead of a "
              "branch. Mention it now, briefly, so the phrase is not scary later. "
              "So there are two levels: HEAD points at a branch, the branch points "
              "at a commit. Most confusing git states are one of those two pointing "
              "somewhere you did not expect."),

    S("FIGURE_LEFT", {
        "figure": F("advance-master"),
        "note": Prose([
            "Committing creates a node and moves the current branch pointer "
            "to it.",
            "The old commit is untouched.",
            "Nothing was rewritten; a pointer moved."])},
        refs=R("3-4"),
        notes="Repeat the phrase from idea one: adds a node, moves a pointer. "
              "They should be able to finish the sentence by now."),

    S("FIGURE_FULL", {
        "figure": F("head-to-testing"),
        "line": Prose(["Switching branches moves HEAD and then rewrites your working tree to "
                       "match the commit the new branch points at."])},
        refs=R("3-6"),
        notes="This explains the error message they will hit within the hour. The "
              "answer is commit, or stash, which is coming in idea seven. That "
              "second part is why git refuses to switch when you have uncommitted "
              "changes it would have to overwrite. It is protecting the one copy of "
              "your work that is not in the object store."),

    S("FIGURE_FULL", {
        "figure": F("advance-testing"),
        "line": Prose(["Commit on the new branch and it moves ahead while the other stays "
                       "where it was."])},
        refs=R("3-7"),
        notes="Freeze on this shape. It is the shape of the entire next idea. The "
              "history has diverged: there is a shared ancestor and two lines of "
              "work after it. Every merge and every rebase in the next section is a "
              "question about what to do with a picture that looks like this."),

    S("COMPARE_TWO", {
        "left_head": Prose(["git checkout used to do two jobs"]),
        "left": Prose([
            "It moved HEAD between branches, and it also restored files from a "
            "commit into your working tree.",
            "Two very different risks behind one word: one is reversible, the "
            "other silently overwrites uncommitted work."]),
        "right_head": Prose(["switch and restore split them"]),
        "right": Prose([
            "`git switch <branch>` moves you. `git switch -c <branch>` creates "
            "and moves.",
            "`git restore <path>` throws away changes to a file. `git restore "
            "--staged <path>` unstages it.",
            "Use these. Checkout still works and every old answer online uses "
            "it."])},
        notes="Say that most search results predate switch and restore, so "
              "they will read checkout everywhere and should mentally "
              "translate."),

    S("APPLICATION", {
        "scenario": Prose([
            "One working week on a small team, using a branch per task rather "
            "than committing everything to main."]),
        "table": Table(["Day", "Branch", "Ended as"],
            [["Mon", "fix/date-parsing", "merged Monday afternoon"],
             ["Tue", "feat/csv-export", "still open Friday"],
             ["Tue", "fix/login-redirect", "merged Wednesday"],
             ["Wed", "spike/try-polars", "abandoned, deleted, no trace"],
             ["Thu", "feat/csv-export", "picked back up, no conflicts"],
             ["Fri", "chore/bump-deps", "merged, reverted Monday"]]),
        "consequence": Prose([
            "The abandoned spike cost nothing because the branch was a file. "
            "The reverted chore was one command because it was one merge. "
            "Neither is true if the whole week went onto main."])},
        notes="This is the slide that answers 'why bother'. The spike is the "
              "point: being able to throw work away cheaply changes what you "
              "are willing to try."),

    S("FIGURE_LEFT", {
        "figure": F("topic-branches-1"),
        "note": Prose([
            "A topic branch is short-lived on purpose.",
            "Days, not months. The longer it lives the further it drifts from "
            "main and the worse the eventual merge.",
            "If a branch is weeks old, the problem is the branch, not git."])},
        refs=R("3-19"),
        notes="Give the rule of thumb: if you cannot merge it this week, split "
              "the task."),
])

# ─ idea 4 · joining two lines of work ─────────────────────────────────────── #

i4 = Idea("Joining two lines of work",
    opener=S("SECTION_OPEN_FIGURE", {
        "header": Prose(["Two ways to combine branches, and they disagree "
                         "about what history should say afterwards"]),
        "figure": F("basic-branching-2"),
        "lede": Prose(["Merge records what happened. Rebase records what you "
                       "wish had happened."])},
        refs=R("3-11"),
        notes="Both are correct. The argument is about audience: history is "
              "read by people, and you are choosing what to show them."),
    slides=[
    S("FIGURE_FULL", {
        "figure": F("basic-branching-1"),
        "line": Prose(["One branch, three commits, and a bug report about to "
                       "arrive. Everything that follows starts here."])},
        refs=R("3-10"),
        notes="Keep this fast. It is a landing slide, not a teaching slide."),

    S("FIGURE_LEFT", {
        "figure": F("basic-branching-2"),
        "note": Prose([
            "`git switch -c iss53` creates a branch and moves HEAD to it.",
            "Both branch pointers now name the same commit.",
            "Nothing has been copied."])},
        refs=R("3-11"),
        notes="Note both labels on one node. People expect branching to "
              "duplicate something."),

    S("FIGURE_LEFT", {
        "figure": F("basic-branching-3"),
        "note": Prose([
            "Work on the branch, commit, and its pointer moves ahead.",
            "main has not moved.",
            "One line of history so far, just with two names on it."])},
        refs=R("3-12"),
        notes="Still no divergence. That comes next, and it is the moment the "
              "interesting questions start."),

    S("FIGURE_FULL", {
        "figure": F("basic-branching-4"),
        "line": Prose(["Something urgent arrives, so you switch back to main and branch "
                       "again from there."])},
        refs=R("3-13"),
        notes="Emphasise that divergence is normal. Beginners read the diverged "
              "shape as damage. Now two branches start from the same commit and go "
              "different ways. This is divergence, and it is not a problem. It is "
              "the normal state of any repository with more than one person in it."),

    S("FIGURE_FULL", {
        "figure": F("basic-branching-5"),
        "line": Prose(["The hotfix is finished and committed on its own branch."])},
        refs=R("3-14"),
        notes="Phrase the question exactly this way. Merge and rebase are two "
              "answers to it. Now three pointers name three different commits, and "
              "the graph genuinely forks. The question git is about to ask is: "
              "which of these do you want the branch you are standing on to "
              "include?"),

    S("FIGURE_FULL", {
        "figure": F("basic-branching-6"),
        "line": Prose(["When the branch you are merging is directly ahead of you, there is "
                       "nothing to combine."])},
        refs=R("3-15"),
        notes="If they only remember one thing: a fast-forward is a pointer move. "
              "It is why many merges leave no trace. Git moves the pointer forward "
              "and calls it a fast-forward. No merge commit is made, because no "
              "decision was needed. This is the most common merge and it is not "
              "really a merge."),

    S("FIGURE_FULL", {
        "figure": F("basic-merging-2"),
        "line": Prose(["When both branches have moved, git finds the common ancestor, "
                       "combines the two sets of changes, and records the result as a new "
                       "commit with two parents."])},
        refs=R("3-17"),
        notes="Point at the two arrows. This is the shape people mean when they "
              "complain about a messy history. That two-parent commit is the only "
              "kind of node in the graph that has more than one arrow leaving it, "
              "and it is the permanent record that two lines of work existed."),

    S("FIGURE_LEFT", {
        "figure": F("basic-rebase-1"),
        "note": Prose([
            "The same diverged picture.",
            "Rebase asks a different question: what if my work had started "
            "from the tip of main instead of where it actually started?"])},
        refs=R("3-27"),
        notes="Rebase is a rewriting of the premise, not of the content."),

    S("FIGURE_FULL", {
        "figure": F("basic-rebase-3"),
        "line": Prose(["Git takes the changes introduced by each of your commits, and "
                       "applies them one at a time on top of the other branch."])},
        refs=R("3-29"),
        notes="New identities is the fact everything about rebase safety follows "
              "from. Slow down here. The results are new commits with new "
              "identities. Same changes, different parents, different checksums. "
              "The originals are still in the object store, unreferenced, until git "
              "collects them."),

    S("FIGURE_FULL", {
        "figure": F("basic-rebase-4"),
        "line": Prose(["Move the branch pointer forward and the history is a straight line."])},
        refs=R("3-30"),
        notes="Stress that the resulting tree is identical to the merge result. The "
              "difference is entirely in the history. `git log` reads as though the "
              "work was done in order, because it now was. Nothing was lost, and "
              "nothing about the final files differs from the merge. Only the shape "
              "of the record changed."),

    S("FIGURE_FULL", {
        "figure": F("perils-of-rebasing-3"),
        "line": Prose(["Rebasing commits somebody else already has gives them two copies of "
                       "your work:"])},
        refs=R("3-33"),
        notes="This is the failure people mean when they say rebase is dangerous. "
              "It is not dangerous, it is antisocial in one specific circumstance. "
              "the originals they fetched, and the rewritten ones you pushed. Their "
              "next merge brings both in. The same change appears twice in the "
              "history, and nobody can tell which copy is authoritative."),

    S("QUOTE_SOURCE", {
        "quote": Quote("Do not rebase commits that exist outside your "
                       "repository and that people may have based work on.",
                       name="Pro Git", handle="Chacon and Straub",
                       date="2nd edition, ch. 3.6",
                       url="https://git-scm.com/book/en/v2/Git-Branching-Rebasing"),
        "note": Prose(["The whole of rebase safety in one sentence. Note what "
                       "it does not say: not that rebasing is dangerous, but "
                       "that rebasing other people's copies is."])},
        notes="Read it out loud, slowly. It is the most useful sentence in the "
              "git documentation for a beginner."),

    S("APPLICATION", {
        "scenario": Prose([
            "The rule that keeps a team out of the situation two slides back, "
            "stated once and applied without exception."]),
        "table": Table(["Where the commits are", "What to do", "Why"],
            [["only on your machine", "rebase freely", "nobody can be holding a copy"],
             ["pushed to your own branch", "rebase, force-with-lease", "only you build on it"],
             ["pushed to a shared branch", "merge, never rebase", "others have the originals"],
             ["main, ever", "merge", "everyone has the originals"]]),
        "consequence": Prose([
            "Rebase before you push, merge after you have pushed. One "
            "sentence, and it covers every case in the table. Use "
            "`--force-with-lease` rather than `--force`, because it refuses if "
            "somebody else pushed while you were working."])},
        notes="Write this sentence on the board and leave it there for the "
              "rest of the course."),

    S("COMPARE_TWO", {
        "left_head": Prose(["Merge keeps the shape of what happened"]),
        "left": Prose([
            "The record shows two people worked at once, and when their work "
            "came together.",
            "Nothing is rewritten, so a commit you have seen never changes "
            "under you.",
            "The cost is a history that is a graph rather than a list, which "
            "is harder to read and to bisect."]),
        "right_head": Prose(["Rebase keeps the shape you wish had happened"]),
        "right": Prose([
            "The record is a straight line, each commit applied to the one "
            "before it, easy to read and to bisect.",
            "The cost is that commits are rewritten, so it is only safe while "
            "you are the only person holding them."])},
        notes="Do not declare a winner. Say the team picks one, writes it "
              "down, and stops arguing about it."),

    S("FIGURE_FULL", {
        "figure": F("integration-manager"),
        "line": Prose(["Which one your team uses is a policy, decided once and written in "
                       "the contributing guide, not chosen per pull request."])},
        refs=R("5-2"),
        notes="Connect back: this is the same graph, with a social convention about "
              "who moves which pointer. In the integration-manager pattern here, "
              "contributors push to their own public copies and one person merges. "
              "The rule about rebasing before pushing is what makes those copies "
              "safe to rebase."),
])

# ─ idea 5 · when git cannot decide ────────────────────────────────────────── #

i5 = Idea("When git cannot decide",
    opener=S("SECTION_OPEN", {
        "header": Prose(["A conflict is git refusing to guess"]),
        "lede": Prose(["It is not an error, and nothing is broken. Two people "
                       "changed the same lines and git will not pick."])},
        notes="Set the tone here. Beginners read the word conflict as damage "
              "and start deleting things."),
    slides=[
    S("CODE_FULL", {
        "code": Code([
            "def timeout_seconds():",
            "<<<<<<< HEAD",
            "    return 30",
            "=======",
            "    return 60",
            ">>>>>>> feat/slower-retries",
        ], lang="python"),
        "note": Prose([
            "Everything between `<<<<<<<` and `=======` is what is on the "
            "branch you are standing on. Everything from `=======` to "
            "`>>>>>>>` is what is coming in, and the name after the arrows "
            "tells you where from.",
            "The markers are ordinary text that git wrote into your file. Your "
            "job is to make the file correct and delete all three lines."])},
        notes="Say the markers are text, not a special mode. People think they "
              "are in some state they have to escape."),

    S("CODE_TRACE", {
        "code": Code([
            "$ git merge feat/slower-retries",
            "Auto-merging src/config.py",
            "CONFLICT (content): Merge conflict in src/config.py",
            "Automatic merge failed; fix conflicts and commit.",
            "",
            "# edit src/config.py, delete the markers",
            "",
            "$ git add src/config.py",
            "$ git commit",
            "[main 8f2a1c9] Merge branch 'feat/slower-retries'",
        ], lang="bash"),
        "trace": Prose([
            "Four steps, always the same.",
            "Read the markers. Edit the file. `add` the file, which is how you "
            "tell git you decided. Commit."]),
        "note": Prose(["`git add` on a conflicted file means resolved. That is "
                       "the only thing about this procedure that is not "
                       "obvious from the output."])},
        notes="The add-means-resolved step is the one people miss. Say it "
              "twice."),

    S("CODE_FULL", {
        "code": Code([
            "$ git status",
            "On branch main",
            "You have unmerged paths.",
            "  (fix conflicts and run \"git commit\")",
            "  (use \"git merge --abort\" to abort the merge)",
            "",
            "Unmerged paths:",
            "  (use \"git add <file>...\" to mark resolution)",
            "        both modified:   src/config.py",
            "",
            "no changes added to commit",
        ], lang="bash"),
        "note": Prose([
            "Status during a conflict lists exactly which files are unresolved "
            "and prints the two commands that end the situation. There is "
            "never a need to guess how far through you are."])},
        notes="Run status after every step during a conflict. It is the map."),

    S("APPLICATION", {
        "scenario": Prose([
            "The conflict is in package-lock.json, four thousand lines of "
            "generated dependency resolution, and both sides changed hundreds "
            "of them."]),
        "table": Table(["Approach", "Result"],
            [["read the markers and merge by hand", "hours, and a lockfile that resolves to nothing valid"],
             ["take theirs", "your new dependency disappears"],
             ["take yours", "their new dependency disappears"],
             ["delete it and regenerate", "correct, and takes one command"]]),
        "consequence": Prose([
            "A generated file is not resolved, it is regenerated. Check out "
            "either side, run the tool that produces it, and commit the "
            "output. The same reasoning applies to any build artifact that "
            "reached the repository."])},
        notes="This is the one conflict beginners genuinely cannot solve by "
              "reading, and the answer is to stop reading."),

    S("CODE_TRACE", {
        "code": Code([
            "$ git merge --abort",
            "",
            "$ git status",
            "On branch main",
            "nothing to commit, working tree clean",
            "",
            "# and for a rebase that went wrong",
            "$ git rebase --abort",
        ], lang="bash"),
        "trace": Prose([
            "There is a way out of every half-finished operation.",
            "Abort restores the state you were in before you started, exactly.",
            "Nothing is lost by trying."]),
        "note": Prose(["Knowing the abort exists is what makes it reasonable "
                       "to attempt a merge you are unsure about."])},
        notes="End the section here, on the exit. It is the antidote to the "
              "fear the word conflict creates."),
])

# ─ idea 6 · reading history ───────────────────────────────────────────────── #

i6 = Idea("Reading history",
    opener=S("SECTION_OPEN", {
        "header": Prose(["History is only worth keeping if you can question it"]),
        "lede": Prose(["Four commands, and the last one will find you a bug "
                       "somebody introduced three years ago."])},
        notes="Frame this as debugging, not archaeology. It is the section "
              "that pays for the other seven."),
    slides=[
    S("CODE_FULL", {
        "code": Code([
            "$ git log --oneline --graph --all --decorate",
            "*   8f2a1c9 (HEAD -> main) Merge branch 'feat/csv-export'",
            "|\\",
            "| * 3b91de4 (feat/csv-export) Quote fields containing commas",
            "| * a7c0f22 Write the header row from the schema",
            "* | 5d18ba0 (origin/main) Fix the off-by-one in the range check",
            "|/",
            "* 91b2c8d Add the parser skeleton",
        ], lang="bash"),
        "note": Prose([
            "The graph on the left is the same picture from idea four, drawn "
            "in characters. The fork, the two lines, and the merge that joins "
            "them are all visible."])},
        notes="Have them run this in a real repository now. It is the moment "
              "the diagrams and the tool become one thing."),

    S("TABLE_LEDE", {
        "lede": Prose(["Four flags turn git log from a list into the picture "
                       "you have been drawing all morning."]),
        "table": Table(["Flag", "What it changes", "Why you want it"],
            [["--oneline", "one commit per line", "a screen holds forty commits, not four"],
             ["--graph", "draws the parent edges", "you see branches and merges"],
             ["--all", "all branches, not the current one alone", "otherwise you see one line and conclude it is linear"],
             ["--decorate", "shows branch and tag names", "you learn where the pointers are"]]),
        "note": Prose([
            "Learn them as one string rather than four flags. Put it in an "
            "alias and you will use it twenty times a day."])},
        notes="Give them the alias: git config --global alias.lg \"log "
              "--oneline --graph --all --decorate\"."),

    S("CODE_TRACE", {
        "code": Code([
            "$ git diff",
            "diff --git a/src/parser.py b/src/parser.py",
            "index 2a1f9c3..8b40e17 100644",
            "--- a/src/parser.py",
            "+++ b/src/parser.py",
            "@@ -14,7 +14,7 @@ def parse(row):",
            "-    return row[:n]",
            "+    return row[:n + 1]",
        ], lang="diff"),
        "trace": Prose([
            "Plain `diff` shows what you have changed and have not staged.",
            "It answers: what would I lose if I discarded my edits right now?"]),
        "note": Prose(["The `@@` line gives the line numbers and the enclosing "
                       "function, which is usually enough context to know what "
                       "you were doing."])},
        notes="Say which question each of the three diffs answers. That framing "
              "is what makes them stick."),

    S("CODE_TRACE", {
        "code": Code([
            "$ git diff --staged",
            "diff --git a/README.md b/README.md",
            "index 91b2c8d..d9f2ff4 100644",
            "--- a/README.md",
            "+++ b/README.md",
            "@@ -1,3 +1,5 @@",
            " # parser",
            "+",
            "+Reads fixed-width records.",
        ], lang="diff"),
        "trace": Prose([
            "`--staged` shows what is in the staging area.",
            "It answers: what exactly am I about to commit?",
            "Run it before every commit and your history improves immediately."]),
        "note": Prose(["Also spelled `--cached`. The two are the same flag and "
                       "you will meet both in older answers."])},
        notes="Recommend this as a habit: diff --staged, then commit. It "
              "catches the debugging print you forgot."),

    S("CODE_TRACE", {
        "code": Code([
            "$ git diff HEAD~3",
            "# everything that changed in the last three commits",
            "",
            "$ git diff main..feat/csv-export",
            "# what the branch adds, compared to main",
            "",
            "$ git diff --stat HEAD~10",
            " src/parser.py   | 42 ++++++++---",
            " tests/test_parser.py | 18 +++++",
            " 2 files changed, 53 insertions(+), 7 deletions(-)",
        ], lang="bash"),
        "trace": Prose([
            "Give diff any two points and it compares them.",
            "`HEAD~3` means three commits back along the first parent.",
            "`--stat` gives the shape of a change before you read it."]),
        "note": Prose(["`--stat` first, then the full diff for the files that "
                       "look surprising. Reading a large diff top to bottom is "
                       "how you miss things."])},
        notes="The stat-then-read habit is what separates people who review "
              "code well from people who scroll."),

    S("FIGURE_FULL", {
        "figure": F("double-dot"),
        "line": Prose(["`main..feature` means the commits reachable from feature but not "
                       "from main, which is what the branch adds."])},
        refs=R("7-1"),
        notes="Two dots is the one they will use daily. Three dots is worth "
              "recognising when they see it in tooling. `main...feature` with three "
              "dots means the commits in either but not both, which is how the two "
              "have diverged. The difference matters most when you are asking what "
              "a pull request contains."),

    S("CODE_FULL", {
        "code": Code([
            "$ git blame -L 40,44 src/parser.py",
            "5d18ba01 (Sara Ali    2024-11-02 16:41:09 +0400 40)  n = width - 1",
            "91b2c8de (Abdulrahman 2023-04-18 09:12:55 +0400 41)  if n < 0:",
            "91b2c8de (Abdulrahman 2023-04-18 09:12:55 +0400 42)      raise ValueError",
            "5d18ba01 (Sara Ali    2024-11-02 16:41:09 +0400 43)  return row[:n + 1]",
        ], lang="bash"),
        "note": Prose([
            "Every line gets the commit that last touched it, its author and "
            "its date. `-L` restricts it to a range so you are not reading a "
            "whole file.",
            "The commit id is the useful part: take it to `git show` and read "
            "the message, which is where the reason lives."])},
        notes="Warn them off using blame to assign fault. Its value is that it "
              "gets you to a commit message."),

    S("APPLICATION", {
        "scenario": Prose([
            "A test that passed last month fails today. Nobody remembers "
            "touching that area, and the diff since then is four hundred "
            "commits."]),
        "table": Table(["Step", "Command", "What it gives you"],
            [["find when the string appeared", "git log -S 'width - 1' --oneline", "the commits that added or removed it"],
             ["read the change", "git show 5d18ba0", "the diff and the message"],
             ["confirm it is the cause", "git bisect start / good / bad", "the exact commit, in log2(400) steps"],
             ["see who to ask", "git blame -L 40,44 src/parser.py", "a name and a date"]]),
        "consequence": Prose([
            "Nine commits of bisecting to search four hundred. This only works "
            "because every commit is a complete snapshot that can be checked "
            "out and tested, which is where idea one comes back."])},
        notes="This is the reality slide for the section. If they take one "
              "workflow away, make it log -S then bisect."),

    S("CODE_FULL", {
        "code": Code([
            "$ git bisect start",
            "$ git bisect bad                 # the current commit fails",
            "$ git bisect good v2.3.0         # this tag passed",
            "Bisecting: 203 revisions left to test after this (roughly 8 steps)",
            "",
            "$ git bisect run pytest tests/test_parser.py",
            "...",
            "5d18ba01 is the first bad commit",
            "",
            "$ git bisect reset               # always, when you are done",
        ], lang="bash"),
        "note": Prose([
            "Given a command that exits non-zero on failure, `bisect run` does "
            "the whole search without you. Eight checkouts, eight test runs, "
            "one answer, and you were not present for any of it."])},
        notes="Stress bisect reset. People leave a repository in a bisecting "
              "state and then wonder why HEAD is detached."),
])

# ─ idea 7 · the recovery toolkit ──────────────────────────────────────────── #

i7 = Idea("The recovery toolkit",
    opener=S("SECTION_OPEN", {
        "header": Prose(["Almost nothing in git is actually lost"]),
        "lede": Prose(["Fear of git is fear of losing work. This section is "
                       "about why that fear is mostly unfounded."])},
        notes="Say this section is the one that makes them willing to "
              "experiment, which is how they will actually learn the rest."),
    slides=[
    S("CODE_FULL", {
        "code": Code([
            "$ git stash",
            "Saved working directory and",
            "index state WIP on main: 8f2a1c9",
            "",
            "$ git switch main && git pull",
            "$ git switch feat/csv-export",
            "$ git stash pop",
            "",
            "Changes not staged for commit:",
            "    modified: src/exporter.py",
        ], lang="bash"),
        "note": Prose([
            "Stash takes your uncommitted changes off the working tree and "
            "keeps them; `pop` puts them back and forgets the stash, `apply` "
            "puts them back and keeps it.",
            "Use it when git refuses to switch branches because you have "
            "changes it would have to overwrite, which is the error from idea "
            "three."])},
        notes="Warn that a stash is easy to forget. git stash list, and clean "
              "it out weekly."),

    S("CODE_TRACE", {
        "code": Code([
            "$ git log --oneline feat/big-refactor",
            "c4f8e21 Rename everything",
            "9a2b7f0 Fix the timezone bug          <- only this one",
            "1e5d3c8 Start the refactor",
            "",
            "$ git switch main",
            "$ git cherry-pick 9a2b7f0",
            "[main 2d7a1f4] Fix the timezone bug",
        ], lang="bash"),
        "trace": Prose([
            "Cherry-pick copies the changes from one commit onto the branch "
            "you are standing on.",
            "The result is a new commit with a new identity, the same way "
            "rebase produces copies."]),
        "note": Prose(["The honest use is a bug fix trapped on a branch that "
                       "is not ready. Picking commits routinely means the "
                       "branches were wrong."])},
        notes="Mention that a cherry-picked commit merged later can look like "
              "a duplicate. Usually harmless, occasionally confusing."),

    S("FIGURE_FULL", {
        "figure": F("reset-start"),
        "line": Prose(["Reset moves the current branch pointer to a different commit."])},
        refs=R("7-4"),
        notes="Set up the next three slides as one figure changing. Do not let them "
              "read the flags as unrelated options. That is the whole of what it "
              "does; the flag decides how much of the staging area and working tree "
              "come along. Three flags, three distances travelled, and only the "
              "last one can cost you work."),

    S("FIGURE_FULL", {
        "figure": F("reset-soft"),
        "line": Prose(["`--soft` moves the branch pointer and stops."])},
        refs=R("7-6"),
        notes="Give the squash recipe explicitly. It is the most useful thing in "
              "this section for a beginner. Your staging area and working tree are "
              "untouched, so everything from the commits you moved past is now "
              "staged and waiting. This is how you combine the last three commits "
              "into one: reset soft to three back, then commit."),

    S("FIGURE_FULL", {
        "figure": F("reset-mixed"),
        "line": Prose(["`--mixed` is the default."])},
        refs=R("7-7"),
        notes="Mixed being the default is worth saying, because bare `git reset` "
              "appears in a lot of advice with no flag. It moves the pointer and "
              "also resets the staging area, so the changes are still in your files "
              "but no longer staged. This is what `git reset HEAD <file>` was doing "
              "when you unstaged something, before `git restore --staged` existed."),

    S("FIGURE_FULL", {
        "figure": F("reset-hard"),
        "line": Prose(["`--hard` moves the pointer, resets the staging area, and overwrites "
                       "your working tree to match."])},
        refs=R("7-8"),
        notes="Be blunt. Committed work survives hard reset via reflog; uncommitted "
              "work does not survive anything. This is the one command in git that "
              "can destroy work outright, because uncommitted changes were never in "
              "the object store and there is nothing to recover them from."),

    S("FIGURE_FULL", {
        "figure": F("undomerge-revert"),
        "line": Prose(["Revert takes an existing commit, works out the opposite of its "
                       "changes, and records that as a new commit on top."])},
        refs=R("7-11"),
        notes="Revert is the socially safe undo. Reset is the private one. Nothing "
              "is rewritten and nothing disappears. The mistake stays in the "
              "history and so does the correction, which is exactly what you want "
              "on a branch other people have."),

    S("COMPARE_TWO", {
        "left_head": Prose(["Reset, for mistakes nobody has seen"]),
        "left": Prose([
            "Rewrites where your branch points, so the commits you moved past "
            "vanish from the branch.",
            "Safe while the commits are only on your machine. If you have "
            "pushed them, resetting means force-pushing, and everyone holding "
            "the originals gets the duplicate-history problem from idea four."]),
        "right_head": Prose(["Revert, for mistakes that are published"]),
        "right": Prose([
            "Adds a commit rather than removing one, so anybody who already "
            "fetched is unaffected.",
            "The history is longer and completely honest. On main this is "
            "almost always the right answer."])},
        notes="Same rule as rebase versus merge, and worth saying so: private "
              "history can be rewritten, published history is appended to."),

    S("APPLICATION", {
        "scenario": Prose([
            "You deleted a branch an hour ago, having decided the work was "
            "wrong, and have now decided it was not."]),
        "table": Table(["Step", "Command", "Result"],
            [["find HEAD's history", "git reflog", "every position, timestamped"],
             ["spot the commit", "HEAD@{14}: Rename everything", "the deleted branch tip"],
             ["put a branch on it", "git switch -c old-name c4f8e21", "the branch is back"],
             ["confirm", "git log --oneline", "every commit is there"]]),
        "consequence": Prose([
            "The commits were never deleted. Deleting a branch removed the "
            "pointer, and the objects stay until garbage collection, which by "
            "default leaves unreferenced objects alone for ninety days. "
            "Reflog is the log of pointer moves."])},
        notes="This is the slide that ends the fear. Reflog is local and only "
              "covers your own machine, which is worth saying."),

    S("TABLE_LEDE", {
        "lede": Prose(["The whole toolkit, sorted by how much damage it can "
                       "do."]),
        "table": Table(["Command", "Rewrites history", "Can lose work"],
            [["git stash", "no", "no"],
             ["git revert", "no", "no"],
             ["git cherry-pick", "no", "no"],
             ["git reset --soft", "yes, locally", "no"],
             ["git reset --mixed", "yes, locally", "no"],
             ["git reset --hard", "yes, locally", "yes"],
             ["git push --force", "yes, for everyone", "yes, theirs"]]),
        "note": Prose([
            "Read the last column. Two commands in the whole toolkit can "
            "destroy something, and both of them say so in their name."])},
        notes="Close the section on this table. It is the summary they will "
              "photograph."),
])

# ─ idea 8 · github, fork to merged ────────────────────────────────────────── #

i8 = Idea("GitHub, fork to merged",
    opener=S("SECTION_OPEN_FIGURE", {
        "header": Prose(["GitHub adds a social protocol on top of the graph"]),
        "figure": F("centralized"),
        "lede": Prose(["Git does not know what a pull request is. Everything in "
                       "this section is convention, not mechanism."])},
        refs=R("5-1"),
        notes="Worth saying plainly. People conflate the two for years, and it "
              "makes GitHub outages feel like git outages."),
    slides=[
    S("FIGURE_FULL", {
        "figure": F("local"),
        "line": Prose(["A remote is a name for somebody else's copy. `origin` "
                       "is the default name for the one you cloned, and it "
                       "carries no authority."])},
        refs=R("5-1"),
        notes="Say origin is a nickname, not a role. Beginners treat it as "
              "the master copy."),

    S("FIGURE_FULL", {
        "figure": F("remote-branches-1"),
        "line": Prose(["When you clone, git records where their branches were at that moment "
                       "as remote-tracking branches, written `origin/main`."])},
        refs=R("3-22"),
        notes="This is the single most misunderstood object in git. origin/main is "
              "local. That is a local pointer holding your last known position of "
              "their branch. It updates only when you fetch, so it can be days "
              "stale and git will not warn you."),

    S("FIGURE_FULL", {
        "figure": F("remote-branches-2"),
        "line": Prose(["You commit locally and your `main` moves ahead."])},
        refs=R("3-23"),
        notes="Point at each of the three. The picture explains 'your branch is "
              "ahead by 1 commit' better than the message does. Meanwhile someone "
              "pushes to the server and their branch moves too. Your `origin/main` "
              "has not moved, because nothing on your machine has spoken to the "
              "server. All three pointers now disagree, and none of them is wrong."),

    S("FIGURE_FULL", {
        "figure": F("remote-branches-3"),
        "line": Prose(["`git fetch origin` moves `origin/main` to where the server actually "
                       "is."])},
        refs=R("3-24"),
        notes="Fetch then log then merge. Three commands, no surprises. This is the "
              "habit to leave them with. Your own `main` does not move and your "
              "files do not change. Now `git log main..origin/main` tells you "
              "exactly what you are about to merge, before you merge it."),

    S("FIGURE_LEFT", {
        "figure": F("forkbutton"),
        "note": Prose([
            "A fork is a copy of the repository on the server, under your "
            "account, that you are allowed to push to.",
            "It exists because you cannot push to a repository you do not have "
            "write access to.",
            "Inside a team with write access, you branch instead."])},
        refs=R("6-1"),
        notes="Clarify when to fork and when to branch. Beginners fork their "
              "own team's repository and confuse everyone."),

    S("TABLE_FULL", {
        "table": Table(["Step", "Where it happens", "Command or action"],
            [["fork", "GitHub", "the Fork button, once per project"],
             ["clone", "your machine", "git clone <your fork url>"],
             ["branch", "your machine", "git switch -c fix/typo-in-readme"],
             ["commit", "your machine", "git add, git commit"],
             ["push", "to your fork", "git push -u origin fix/typo-in-readme"],
             ["pull request", "GitHub", "compare your branch to their main"],
             ["review", "GitHub", "they comment, you push more commits"],
             ["merge", "GitHub", "a maintainer presses the button"]]),
        "note": Prose([
            "Eight steps, and only four of them are git. The rest is a website "
            "agreeing to run the merge for you."])},
        notes="Count the git steps out loud. It reinforces that the protocol "
              "is a layer on top."),

    S("PROSE_SINGLE", {
        "body": Prose([
            "A pull request names two branches: the one you want merged and "
            "the one you want it merged into. Everything else on the page is "
            "conversation attached to that pair.",
            "It is not a git object and git has never heard of it. Delete the "
            "branch and the pull request is still there, because it is a row "
            "in GitHub's database that happens to reference a branch name.",
            "This is why a pull request survives a force-push, why it updates "
            "itself when you push again, and why moving a project off GitHub "
            "takes the commits with it and leaves the discussion behind."])},
        notes="Say plainly that git does not know what a pull request is. "
              "People conflate the two for years and it makes a GitHub outage "
              "feel like a git outage."),

    S("FIGURE_FULL", {
        "figure": F("blink-03-pull-request-open"),
        "line": Prose(["The title and description are read by every reviewer and by everyone "
                       "who finds this change in three years."])},
        refs=Refs([PG + ", ch. 6"]),
        notes="Green tick fatigue is real. Say explicitly that mergeable and "
              "correct are unrelated. The same rules as a commit message apply: "
              "what you were trying to do, and why. `Able to merge` means GitHub "
              "could fast-forward or merge cleanly right now. It is not a statement "
              "about whether the code is correct."),

    S("APPLICATION", {
        "scenario": Prose([
            "You open your first pull request to a project you do not maintain "
            "and a red cross appears within ninety seconds."]),
        "table": Table(["What it means", "What it does not mean"],
            [["a job ran your branch, something failed", "the maintainers rejected you"],
             ["the log names the test and the line", "you have broken the project"],
             ["main is untouched; your commits are not on it", "close it and start again"],
             ["push a fix to the same branch", "open a second pull request"]]),
        "consequence": Prose([
            "A red cross is information, not a verdict. The branch is what "
            "keeps main safe while you work it out, which is the entire reason "
            "branches exist."])},
        notes="New contributors read a red cross as rejection and close the "
              "pull request, which throws away the review. Show the log for a "
              "failing check if you have one to hand."),

    S("FIGURE_FULL", {
        "figure": F("pr-02-merge-fix"),
        "line": Prose(["Fix it on the same branch and push again: the pull "
                       "request updates itself."])},
        refs=Refs([PG + ", ch. 6"]),
        notes="A pull request points at a branch, not at a set of commits, so "
              "the checks re-run on the new tip. There is no need to close it "
              "and open another, and doing so throws away the review "
              "conversation. Connect it back to pointers explicitly: this is "
              "the same pointer-versus-node distinction from idea three, "
              "wearing a web interface."),

    S("COMPARE_TWO", {
        "left_head": Prose(["Three buttons, three histories"]),
        "left": Prose([
            "Create a merge commit: your commits land, plus a two-parent "
            "commit recording that the branch existed.",
            "Squash and merge: one new commit containing everything, and your "
            "individual commits do not land at all.",
            "Rebase and merge: your commits are replayed onto main, with no "
            "merge commit."]),
        "right_head": Prose(["Which one to press"]),
        "right": Prose([
            "Squash when the branch is one logical change made over twenty "
            "messy commits, which is most pull requests.",
            "Merge when the individual commits are worth keeping and the "
            "branch was long.",
            "Rebase when you want a linear history and every commit already "
            "stands alone. Whatever you choose, choose it once for the "
            "project, not per pull request."])},
        notes="Most teams should default to squash and stop thinking about "
              "it."),

    S("TABLE_LEDE", {
        "lede": Prose(["Five small repositories this week, then one push a day "
                       "for a year."]),
        "table": Table(["Repository", "What it proves you can do"],
            [["dotfiles", "init, commit, push, and a .gitignore that matters"],
             ["a script you already wrote", "adding history to something that had none"],
             ["a fork of a project you use", "fork, branch, pull request, review"],
             ["notes from this course", "a commit a day, and readable messages"],
             ["a deliberate disaster", "conflict, reset --hard, reflog recovery"]]),
        "note": Prose([
            "The fifth one is the one that matters. Break a repository on "
            "purpose, where nothing is at stake, and recover it."])},
        notes="Insist on the deliberate disaster. It is the difference between "
              "knowing git and being fluent in it."),

    S("QUOTE_SOURCE", {
        "quote": Quote("Git thinks of its data more like a series of snapshots "
                       "of a miniature filesystem.",
                       name="Pro Git", handle="Chacon and Straub",
                       date="2nd edition, ch. 1",
                       url="https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F"),
        "note": Prose(["Worth rereading after two days of commands. Everything "
                       "in this course was a consequence of that sentence, and "
                       "the sentence is on page one of a book you can read for "
                       "nothing."])},
        notes="Point them at the book. It is free, it is the source of every "
              "figure in this deck, and it is better than any tutorial they "
              "will find by searching."),
])

# ─ closing ────────────────────────────────────────────────────────────────── #

closing = S("CLOSING", {
    "header": Prose(["Every command adds a node or moves a pointer"]),
    "body": Prose(["If a git command ever surprises you, draw the graph before "
                   "and after. The surprise is always in the pointers."])},
    notes="End on the sentence from slide two. Do not summarise; the room has "
          "had enough summary. Say it once and stop.")

deck = Deck("Git and GitHub fluency", title_slide=title,
            ideas=[i1, i2, i3, i4, i5, i6, i7, i8], closing=closing)

print(deck.report())
r = render_deck(deck, HERE)
print(f"\nrendered {r['slides']} slides")
