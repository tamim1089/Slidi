<!--
A worked example, to show what the templates look like once filled.

Every slot below is filled straight from slidi/pillar1_manuscript/examples/git.yaml,
the `snapshots` and `history` ideas. Nothing here was written fresh. The point the
example makes: filling a template's slots is the same act as teaching, because the slots
are the manuscript's teaching fields, so a filled slide carries a real move and cannot
come out empty.

This module carries no figure on purpose, so it invents nothing. In a real build the
figure-left template (05) would take the path pillar 2 resolved from the progit source.
Render check: needs the framework stylesheet (or templates/_contract.css) and the Kt
component from the design bible. No mustache remains, so it renders as authored.

  templates used, in order: 01 title, 02 map, 03 analogy, 04 meaning-first,
  23 define-term, 11 equation-callouts, 19 check-question, 25 section-gain
-->
---
theme: default
canvasWidth: 980
aspectRatio: 16/9
transition: none
---

<!-- 01 title -->
---
layout: cover
class: cover
---

# Git and GitHub fluency

<p class="spine">Every git command adds a node to a graph or moves a pointer.</p>

<p class="by">A Slidi deck<br>Built from the manuscript, held to the eighty principles</p>

---

<!-- 02 map -->
---
layout: default
class: map
---

# Version control is how a team edits the same files without overwriting each other

<p class="map-prose">Git is one version control tool. This deck is the model underneath its
commands, so the commands stop being magic and become moves on a graph you can picture.</p>

<div class="narrow">
  <span class="step">editing files</span>
  <span class="sep">&rsaquo;</span>
  <span class="step">editing them as a team</span>
  <span class="sep">&rsaquo;</span>
  <span class="here">the graph git keeps underneath</span>
</div>

---

<!-- 03 analogy -->
---
layout: default
class: default
---

# A commit is a photograph of your whole project

<div class="maps">
  <div class="known">
    <h3>What you already do</h3>
    <p>Saving a file named report-final-v3, a row of dated copies you can go back to.</p>
  </div>
  <span class="arrow">&rarr;</span>
  <div class="newthing">
    <h3>What git does properly</h3>
    <p>One photograph of every file at that moment, with a note that points at the photograph before it.</p>
  </div>
</div>

<!--
Do not define version control yet. Ask who has saved a file named report final v3. That
instinct is the whole idea, and git does it properly.
-->

---

<!-- 04 meaning-first -->
---
layout: default
class: default
---

# A commit is a snapshot, not a stored difference

<p class="lede">A commit is one photograph of every file at that moment, with a note that
points at the commit taken before it.</p>

<p>Follow the notes backward and you have the whole history. The rest of git is a
convention on top of that.</p>

---

<!-- 23 define-term -->
---
layout: default
class: default
---

# The word for one photograph is a snapshot

<div class="termdef">
  <div class="term">snapshot</div>
  <p class="plain">the recorded state of every file at one moment <span class="name">plain name</span></p>
  <p class="eg">Save three files and commit. The commit holds a snapshot of all three, as they were when you saved.</p>
</div>

---

<!-- 11 equation-callouts -->
---
layout: default
class: default
---

# Written out, a commit is a snapshot plus a pointer

<Kt block f="\text{commit} = (\text{tree},\ \text{parent},\ \text{author},\ \text{message})"/>

<div class="ann">
  <div><b>tree</b> the snapshot, every file as it was</div>
  <div><b>parent</b> the pointer to the commit before this one</div>
  <div><b>author</b> who made it, and when</div>
  <div><b>message</b> the note that says why</div>
</div>

<p>The <span class="hl">parent</span> is what makes history a chain rather than a flat list.</p>

<div class="refs">Chacon and Straub, Pro Git, 2nd ed., the git object model. https://git-scm.com/book</div>

---

<!-- 19 check-question -->
---
layout: default
class: default
---

# You commit, change one file, and commit again. What does the second commit store?

<div class="checkpoint">
  <p class="q">Does the second commit copy all your files again?</p>
  <p class="a">No. It reuses the files that did not change and stores only the one that did.
  Run git cat-file -p on it and read the parent line and the reused file hashes.</p>
</div>

<div class="refs">Chacon and Straub, Pro Git, 2nd ed. https://git-scm.com/book</div>

---

<!-- 25 section-gain -->
---
layout: default
class: default
---

# What you can do now

<ul class="gain">
  <li>You can say what a commit physically is, a snapshot with a pointer to the one before it.</li>
  <li>You can say why git history is a chain and not a flat list.</li>
</ul>
