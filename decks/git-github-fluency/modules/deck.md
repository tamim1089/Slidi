<div class="slidi t-title">
  <div class="slidi-box s-title z-title">
  <p>Git and GitHub fluency</p>
  </div>
  <div class="slidi-box s-byline z-lede">
  <p>A graph, three places, and a pointer</p>
  </div>
</div>

<!--
Do not read the title. Say: by the end of this you will be able to draw what git is 
doing, which is the only thing that makes the commands memorable.
-->

---

<div class="slidi t-section-open">
  <div class="slidi-box s-header"><div class="slidi-header">Git stores snapshots, not differences</div></div>
  <div class="slidi-box s-lede z-lede">
  <p>Every command you learn today either adds a node to a graph or moves a pointer.</p>
  </div>
</div>

<!--
This is the sentence the whole two days hangs on. Say it, then say you will prove it
 by the end of this section.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/deltas.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Most version control systems store a base file and a list of changes to it over time.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 1-4</div>
</div>

<!--
Name Subversion and CVS. Many in the room will have used one without knowing this wa
s the model underneath. To give you version three they take version one and replay t
wo sets of changes. This is compact and it is why those systems are slow to branch: 
every answer is a computation over a chain of patches.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/snapshots.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Git records what every file looked like at that moment and stores a reference to that set.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 1-5</div>
</div>

<!--
The word snapshot is doing real work here. Every commit is a complete state of the p
roject, not a diff. A file that did not change is not stored again; git stores a lin
k to the identical previous file. So a version is a complete picture, not a recipe f
or building one. That is why checking out a branch is fast.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/commit-and-tree-crop.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>A commit is a small object.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 1-6</div>
</div>

<!--
Cropped to the commit and its tree. In the book this figure continues to the three b
lob objects on the right. It holds an author, a committer, a message, and a pointer 
to a tree, which is the directory listing of the snapshot. The tree lists the files 
by content, so two files with identical contents anywhere in history are stored once
.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/commits-and-parents-crop.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Every commit except the first records the commit that came before it.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 1-7</div>
</div>

<!--
Point at the parent field. This one field is the data structure the rest of the cour
se is about. Follow those parent pointers and you have the entire history, with no s
eparate index of it anywhere. That is the graph. Directed, because parent pointers o
nly go backwards. Acyclic, because a commit cannot be its own ancestor.
-->

---

<div class="slidi t-figure-left">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/data-model-1.png" alt=""/>
  </div>
  <div class="slidi-box s-note z-note">
  <p>One commit, its tree, and the files in it.</p>
  <p>The forty-character name of each object is a checksum of its own contents.</p>
  <p>Change one byte and the name changes.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 10-1</div>
</div>

<!--
Say: the id is not assigned, it is computed. Which means two people who make the sam
e commit get the same id.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/data-model-3.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>A second commit reuses every object that did not change and adds only what did.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 10-3</div>
</div>

<!--
This is the sentence to repeat when someone panics later. Almost nothing is destroye
d, which is why almost everything is recoverable. The two commits share most of thei
r contents. Nothing in this picture is ever edited. Git adds objects and moves point
ers; it does not modify what is already stored.
-->

---

<div class="slidi t-code-trace">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git log --format=%H -1</span>
  <span class='cl'>d9f2ff4a1c3e8b7290a5f4c1e8b7290a5f4c1e8b</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git cat-file -p d9f2ff4</span>
  <span class='cl'>tree  91b2c8de4a0f7c1b5e93a2d8f4c1b5e93a2d8f4c</span>
  <span class='cl'>parent 5a7f3e1b9c2d8a4f6e0b3c7d1a9f5e2b8c4d6a0f</span>
  <span class='cl'>author  Abdulrahman &lt;a@example.com&gt; 1755740000 +0400</span>
  <span class='cl'>committer Abdulrahman &lt;a@example.com&gt; 1755740000 +0400</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>    Fix the off-by-one in the range check</span></code></pre>
  </div>
  <div class="slidi-box s-trace">
  <p>The object store is readable.</p>
  <p><code>cat-file -p</code> prints a raw object.</p>
  <p>Everything on the previous four slides is here in plain text: a tree, a parent, and a message.</p>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Run this on any repository you have. The model is not a teaching simplification, it is the file format.</p>
  </div>
</div>

<!--
Do this live if the room has a terminal. It converts the diagram from a claim into a
n observation.
-->

---

<div class="slidi t-quote-source">
  <div class="slidi-box s-quote">
  <Tweet name="git(1) manual page" handle="NAME" date="git-scm.com" url="https://git-scm.com/docs/git">git - the stupid content tracker</Tweet>
  </div>
  <div class="slidi-box s-note z-note">
  <p>The first line of git's own manual page. Stupid here means it does one thing: it stores content and hands it back. Branching, merging and history are conventions built on top of a store that does not know about them.</p>
  </div>
</div>

<!--
A good place to pause. The joke is also the design: the object store is deliberately
 simple, and everything clever is a layer above it.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>Two people, on two continents, independently make the same change to the same file with the same message and the same timestamp.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>What is compared</th>
      <th>Result</th>
    </tr></thead>
    <tbody>
      <tr><td>the file contents</td><td>one blob object, one name, stored once</td></tr>
      <tr><td>the directory listing</td><td>one tree object, same name</td></tr>
      <tr><td>the commit</td><td>same name, because every input matched</td></tr>
      <tr><td>a single byte differs anywhere</td><td>a completely different name</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>A commit id is a checksum of everything the commit contains, so identity comes from content rather than from a server handing out numbers. That is what lets two clones with no connection between them agree on what history is, and what makes silent corruption detectable rather than invisible.</p>
  </div>
</div>

<!--
This is the property that makes distributed version control possible at all. No cent
ral authority assigns identity.
-->

---

<div class="slidi t-table-lede">
  <div class="slidi-box s-lede">
  <p>Four object types, and one naming rule that applies to all of them.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Object</th>
      <th>What it holds</th>
      <th>Named by</th>
    </tr></thead>
    <tbody>
      <tr><td>blob</td><td>the bytes of one file</td><td>SHA-1 of the contents</td></tr>
      <tr><td>tree</td><td>a directory listing of blobs and trees</td><td>SHA-1 of the listing</td></tr>
      <tr><td>commit</td><td>one tree, its parents, author, message</td><td>SHA-1 of all of it</td></tr>
      <tr><td>tag</td><td>a commit plus a name and a signature</td><td>SHA-1 of all of it</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Four object types and one naming rule. A name is a checksum of the content, so identical content has one name and corruption is detectable rather than silent.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, ch. 10</div>
</div>

<!--
Four types. That is the whole storage layer. Say that out loud, because people expec
t a database.
-->

---

<div class="slidi t-section-open-figure">
  <div class="slidi-box s-header"><div class="slidi-header">A change lives in one of three places</div></div>
  <div class="slidi-box s-figure a-center">
  <img src="/figs/areas.png" alt=""/>
  </div>
  <div class="slidi-box s-lede">
  <p>The middle one is invisible in your editor, and that is why git feels strange for the first week.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 1-8</div>
</div>

<!--
Most beginner confusion is one confusion: the staging area is a real place and nothi
ng in the editor shows it to you.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/areas.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>The working tree is a checkout of one version, pulled out of the object store and put on disk for you to edit.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 1-8</div>
</div>

<!--
Say .git is the repository. The rest of the folder is a convenience copy you are all
owed to break. It is the only one of the three your editor can see. The repository i
s the .git directory. It holds the objects and the pointers, and it is what gets cop
ied when somebody clones.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/areas.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>The staging area is a file listing what the next commit will contain.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 1-8</div>
</div>

<!--
This is the payoff for a beginner: staging is what lets your history be tidier than 
your afternoon was.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/lifecycle.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>A file git has never seen is untracked.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 2-1</div>
</div>

<!--
Walk the arrows once with a finger. Then never draw this diagram again; refer back t
o it. Once committed it is unmodified until you edit it, modified until you stage it
, and staged until you commit. Every arrow here is one command, and `git status` nam
es the state you are in on every line it prints.
-->

---

<div class="slidi t-table-full">
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Command</th>
      <th>What it does</th>
      <th>Which of the three it touches</th>
    </tr></thead>
    <tbody>
      <tr><td>git init</td><td>make a new empty repository here</td><td>creates .git</td></tr>
      <tr><td>git clone &lt;url&gt;</td><td>copy a repository and its history</td><td>all three</td></tr>
      <tr><td>git add &lt;path&gt;</td><td>put this version of the file in the next commit</td><td>working tree to staging</td></tr>
      <tr><td>git commit</td><td>record the staged snapshot as a new node</td><td>staging to repository</td></tr>
      <tr><td>git push</td><td>send your commits to a remote</td><td>repository to theirs</td></tr>
      <tr><td>git fetch</td><td>get their commits, change nothing of yours</td><td>theirs to repository</td></tr>
      <tr><td>git pull</td><td>fetch, then merge into your current branch</td><td>theirs to all three</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Seven commands cover almost every day. Learn which of the three places each one moves work between and you will not need to memorise the rest.</p>
  </div>
</div>

<!--
Do not read the table. Give them fifteen seconds, then say the third column is the o
ne worth learning.
-->

---

<div class="slidi t-code-full">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git status</span>
  <span class='cl'>On branch main</span>
  <span class='cl'>Your branch is ahead of 'origin/main' by 1 commit.</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>Changes to be committed:</span>
  <span class='cl'>  (use "git restore --staged &lt;file&gt;..." to unstage)</span>
  <span class='cl'>        modified:   src/parser.py</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>Changes not staged for commit:</span>
  <span class='cl'>  (use "git add &lt;file&gt;..." to update what will be committed)</span>
  <span class='cl'>        modified:   README.md</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>Untracked files:</span>
  <span class='cl'>        notes.txt</span></code></pre>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Three headings, three of the states from the lifecycle diagram. The parenthesised lines are git telling you the command that moves the file to the state you probably want.</p>
  </div>
</div>

<!--
Read the parenthetical lines out loud. Beginners skip them, and they are the answer 
to the question they are about to ask.
-->

---

<div class="slidi t-compare-two">
  <div class="slidi-box s-left_head">
  <p>git add does not mean add to the repository</p>
  </div>
  <div class="slidi-box s-left">
  <p>It means: this version of this file goes in the next commit.</p>
  <p>Editing the file after adding it leaves the old version staged and the new one unstaged. The same file appears in two sections of <code>git status</code>, which is correct and surprises everyone once.</p>
  </div>
  <div class="slidi-box s-right_head">
  <p>git commit records only what is staged</p>
  </div>
  <div class="slidi-box s-right">
  <p>Not what is in your working tree. Not what you meant.</p>
  <p><code>git commit -a</code> stages every tracked file first, which is convenient and is also how unrelated changes end up in one commit.</p>
  </div>
</div>

<!--
The two-sections surprise is worth demonstrating. Add a file, edit it again, run sta
tus.
-->

---

<div class="slidi t-compare-two">
  <div class="slidi-box s-left_head">
  <p>git fetch downloads</p>
  </div>
  <div class="slidi-box s-left">
  <p>It updates your record of where their branches are and touches nothing you are working on.</p>
  <p>It is always safe. There is no state fetch can put you in that you have to recover from.</p>
  </div>
  <div class="slidi-box s-right_head">
  <p>git pull downloads and merges</p>
  </div>
  <div class="slidi-box s-right">
  <p>It is fetch followed by merge into the branch you are on.</p>
  <p>That second half can conflict, and it can create a merge commit you did not intend. When you are unsure, fetch first and look.</p>
  </div>
</div>

<!--
Recommend fetch-then-look as the default habit for the first month. It costs one com
mand and removes a whole class of surprise.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>You commit a file containing an API key, notice within a minute, and delete it in the next commit.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>What you did</th>
      <th>What is true afterwards</th>
    </tr></thead>
    <tbody>
      <tr><td>deleted the file and committed</td><td>the key is still in the earlier commit</td></tr>
      <tr><td>git rm --cached, committed</td><td>the key is still in the earlier commit</td></tr>
      <tr><td>pushed before noticing</td><td>the key is on the server and in every clone</td></tr>
      <tr><td>the only real fix</td><td>rotate the key, then rewrite history</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>History is append-only, which is the property that makes git trustworthy and also means a secret committed once is committed for good. Write the .gitignore before the first commit.</p>
  </div>
</div>

<!--
This is the slide that makes .gitignore feel urgent instead of administrative. Say: 
assume the key is burned, and rotate it.
-->

---

<div class="slidi t-table-lede">
  <div class="slidi-box s-lede">
  <p>.gitignore holds patterns, one per line, matched against paths relative to the file.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Pattern</th>
      <th>Matches</th>
      <th>Typical use</th>
    </tr></thead>
    <tbody>
      <tr><td>.env</td><td>that exact file in any directory</td><td>secrets</td></tr>
      <tr><td>*.log</td><td>any file ending in .log</td><td>run output</td></tr>
      <tr><td>build/</td><td>a directory and everything in it</td><td>compiled artifacts</td></tr>
      <tr><td>!build/keep.md</td><td>an exception to an earlier rule</td><td>one file you want</td></tr>
      <tr><td>node_modules</td><td>the directory, wherever it appears</td><td>dependencies</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-note z-note">
  <p>The rule of thumb: if a command you can run regenerates it, it does not belong in the repository. Secrets, build output, dependencies, editor settings.</p>
  </div>
</div>

<!--
Mention that a .gitignore entry does nothing for a file that is already tracked; tha
t needs git rm --cached.
-->

---

<div class="slidi t-prose-single">
  <div class="slidi-box s-body">
  <p>A commit message is written for the person who runs <code>git log</code> in a year, and that person is usually you.</p>
  <p>Use the imperative mood, because git itself does: <code>Fix the off-by-one in the range check</code>, not <code>Fixed</code> and not <code>Fixes</code>. Read it as the end of the sentence "applying this commit will...".</p>
  <p>Keep the subject line under fifty characters, because that is what <code>git log --oneline</code> and every web interface will show. Then leave a blank line, because everything after it is the body and tools rely on that blank line to tell them apart.</p>
  <p>The body explains why, not what. The diff already says what changed, in complete detail, forever. What it cannot tell anyone is what you knew at the time: which approach you rejected, which bug report this came from, what will break if somebody reverts it.</p>
  </div>
</div>

<!--
Show them a real log from a project they respect. The Linux kernel and git itself ar
e both good and both freely readable.
-->

---

<div class="slidi t-section-open-figure">
  <div class="slidi-box s-header"><div class="slidi-header">A branch is a file containing forty characters</div></div>
  <div class="slidi-box s-figure a-center">
  <img src="/figs/two-branches.png" alt=""/>
  </div>
  <div class="slidi-box s-lede">
  <p>Everything people tell you about branches being cheap follows from that one fact.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-3</div>
</div>

<!--
Say it literally: .git/refs/heads/main is a text file with a commit id in it. Nothin
g else.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/two-branches.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Creating a branch writes one forty-one byte file. It copies neither your project nor its history.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-3</div>
</div>

<!--
Contrast with older systems where a branch was a server-side directory copy and took
 minutes.
-->

---

<div class="slidi t-quote-source">
  <div class="slidi-box s-quote">
  <Tweet name="Pro Git" handle="Chacon and Straub" date="2nd edition, ch. 3.1" url="https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell">Because a branch in Git is actually a simple file that contains the 40 character SHA-1 checksum of the commit it points to, branches are cheap to create and destroy.</Tweet>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Cheap is not a figure of speech. Creating a branch writes forty-one bytes, and that single fact is why the advice is to branch for everything.</p>
  </div>
</div>

<!--
Let this one sit. Everything about branching workflow follows from the size of that 
file.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/head-to-master.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>HEAD is another pointer, and it points at the branch you are currently on rather than at a commit directly.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-5</div>
</div>

<!--
Detached HEAD is simply HEAD pointing at a commit instead of a branch. Mention it no
w, briefly, so the phrase is not scary later. So there are two levels: HEAD points a
t a branch, the branch points at a commit. Most confusing git states are one of thos
e two pointing somewhere you did not expect.
-->

---

<div class="slidi t-figure-left">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/advance-master.png" alt=""/>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Committing creates a node and moves the current branch pointer to it.</p>
  <p>The old commit is untouched.</p>
  <p>Nothing was rewritten; a pointer moved.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-4</div>
</div>

<!--
Repeat the phrase from idea one: adds a node, moves a pointer. They should be able t
o finish the sentence by now.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/head-to-testing.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Switching branches moves HEAD and then rewrites your working tree to match the commit the new branch points at.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-6</div>
</div>

<!--
This explains the error message they will hit within the hour. The answer is commit,
 or stash, which is coming in idea seven. That second part is why git refuses to swi
tch when you have uncommitted changes it would have to overwrite. It is protecting t
he one copy of your work that is not in the object store.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/advance-testing.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Commit on the new branch and it moves ahead while the other stays where it was.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-7</div>
</div>

<!--
Freeze on this shape. It is the shape of the entire next idea. The history has diver
ged: there is a shared ancestor and two lines of work after it. Every merge and ever
y rebase in the next section is a question about what to do with a picture that look
s like this.
-->

---

<div class="slidi t-compare-two">
  <div class="slidi-box s-left_head">
  <p>git checkout used to do two jobs</p>
  </div>
  <div class="slidi-box s-left">
  <p>It moved HEAD between branches, and it also restored files from a commit into your working tree.</p>
  <p>Two very different risks behind one word: one is reversible, the other silently overwrites uncommitted work.</p>
  </div>
  <div class="slidi-box s-right_head">
  <p>switch and restore split them</p>
  </div>
  <div class="slidi-box s-right">
  <p><code>git switch &lt;branch&gt;</code> moves you. <code>git switch -c &lt;branch&gt;</code> creates and moves.</p>
  <p><code>git restore &lt;path&gt;</code> throws away changes to a file. <code>git restore --staged &lt;path&gt;</code> unstages it.</p>
  <p>Use these. Checkout still works and every old answer online uses it.</p>
  </div>
</div>

<!--
Say that most search results predate switch and restore, so they will read checkout 
everywhere and should mentally translate.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>One working week on a small team, using a branch per task rather than committing everything to main.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Day</th>
      <th>Branch</th>
      <th>Ended as</th>
    </tr></thead>
    <tbody>
      <tr><td>Mon</td><td>fix/date-parsing</td><td>merged Monday afternoon</td></tr>
      <tr><td>Tue</td><td>feat/csv-export</td><td>still open Friday</td></tr>
      <tr><td>Tue</td><td>fix/login-redirect</td><td>merged Wednesday</td></tr>
      <tr><td>Wed</td><td>spike/try-polars</td><td>abandoned, deleted, no trace</td></tr>
      <tr><td>Thu</td><td>feat/csv-export</td><td>picked back up, no conflicts</td></tr>
      <tr><td>Fri</td><td>chore/bump-deps</td><td>merged, reverted Monday</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>The abandoned spike cost nothing because the branch was a file. The reverted chore was one command because it was one merge. Neither is true if the whole week went onto main.</p>
  </div>
</div>

<!--
This is the slide that answers 'why bother'. The spike is the point: being able to t
hrow work away cheaply changes what you are willing to try.
-->

---

<div class="slidi t-figure-left">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/topic-branches-1.png" alt=""/>
  </div>
  <div class="slidi-box s-note z-note">
  <p>A topic branch is short-lived on purpose.</p>
  <p>Days, not months. The longer it lives the further it drifts from main and the worse the eventual merge.</p>
  <p>If a branch is weeks old, the problem is the branch, not git.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-19</div>
</div>

<!--
Give the rule of thumb: if you cannot merge it this week, split the task.
-->

---

<div class="slidi t-section-open-figure">
  <div class="slidi-box s-header"><div class="slidi-header">Two ways to combine branches, and they disagree about what history should say afterwards</div></div>
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-branching-2.png" alt=""/>
  </div>
  <div class="slidi-box s-lede">
  <p>Merge records what happened. Rebase records what you wish had happened.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-11</div>
</div>

<!--
Both are correct. The argument is about audience: history is read by people, and you
 are choosing what to show them.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-branching-1.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>One branch, three commits, and a bug report about to arrive. Everything that follows starts here.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-10</div>
</div>

<!--
Keep this fast. It is a landing slide, not a teaching slide.
-->

---

<div class="slidi t-figure-left">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-branching-2.png" alt=""/>
  </div>
  <div class="slidi-box s-note z-note">
  <p><code>git switch -c iss53</code> creates a branch and moves HEAD to it.</p>
  <p>Both branch pointers now name the same commit.</p>
  <p>Nothing has been copied.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-11</div>
</div>

<!--
Note both labels on one node. People expect branching to duplicate something.
-->

---

<div class="slidi t-figure-left">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-branching-3.png" alt=""/>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Work on the branch, commit, and its pointer moves ahead.</p>
  <p>main has not moved.</p>
  <p>One line of history so far, just with two names on it.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-12</div>
</div>

<!--
Still no divergence. That comes next, and it is the moment the interesting questions
 start.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-branching-4.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Something urgent arrives, so you switch back to main and branch again from there.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-13</div>
</div>

<!--
Emphasise that divergence is normal. Beginners read the diverged shape as damage. No
w two branches start from the same commit and go different ways. This is divergence,
 and it is not a problem. It is the normal state of any repository with more than on
e person in it.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-branching-5.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>The hotfix is finished and committed on its own branch.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-14</div>
</div>

<!--
Phrase the question exactly this way. Merge and rebase are two answers to it. Now th
ree pointers name three different commits, and the graph genuinely forks. The questi
on git is about to ask is: which of these do you want the branch you are standing on
 to include?
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-branching-6.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>When the branch you are merging is directly ahead of you, there is nothing to combine.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-15</div>
</div>

<!--
If they only remember one thing: a fast-forward is a pointer move. It is why many me
rges leave no trace. Git moves the pointer forward and calls it a fast-forward. No m
erge commit is made, because no decision was needed. This is the most common merge a
nd it is not really a merge.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-merging-2.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>When both branches have moved, git finds the common ancestor, combines the two sets of changes, and records the result as a new commit with two parents.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-17</div>
</div>

<!--
Point at the two arrows. This is the shape people mean when they complain about a me
ssy history. That two-parent commit is the only kind of node in the graph that has m
ore than one arrow leaving it, and it is the permanent record that two lines of work
 existed.
-->

---

<div class="slidi t-figure-left">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-rebase-1.png" alt=""/>
  </div>
  <div class="slidi-box s-note z-note">
  <p>The same diverged picture.</p>
  <p>Rebase asks a different question: what if my work had started from the tip of main instead of where it actually started?</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-27</div>
</div>

<!--
Rebase is a rewriting of the premise, not of the content.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-rebase-3.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Git takes the changes introduced by each of your commits, and applies them one at a time on top of the other branch.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-29</div>
</div>

<!--
New identities is the fact everything about rebase safety follows from. Slow down he
re. The results are new commits with new identities. Same changes, different parents
, different checksums. The originals are still in the object store, unreferenced, un
til git collects them.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/basic-rebase-4.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Move the branch pointer forward and the history is a straight line.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-30</div>
</div>

<!--
Stress that the resulting tree is identical to the merge result. The difference is e
ntirely in the history. `git log` reads as though the work was done in order, becaus
e it now was. Nothing was lost, and nothing about the final files differs from the m
erge. Only the shape of the record changed.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/perils-of-rebasing-3.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Rebasing commits somebody else already has gives them two copies of your work:</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-33</div>
</div>

<!--
This is the failure people mean when they say rebase is dangerous. It is not dangero
us, it is antisocial in one specific circumstance. the originals they fetched, and t
he rewritten ones you pushed. Their next merge brings both in. The same change appea
rs twice in the history, and nobody can tell which copy is authoritative.
-->

---

<div class="slidi t-quote-source">
  <div class="slidi-box s-quote">
  <Tweet name="Pro Git" handle="Chacon and Straub" date="2nd edition, ch. 3.6" url="https://git-scm.com/book/en/v2/Git-Branching-Rebasing">Do not rebase commits that exist outside your repository and that people may have based work on.</Tweet>
  </div>
  <div class="slidi-box s-note z-note">
  <p>The whole of rebase safety in one sentence. Note what it does not say: not that rebasing is dangerous, but that rebasing other people's copies is.</p>
  </div>
</div>

<!--
Read it out loud, slowly. It is the most useful sentence in the git documentation fo
r a beginner.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>The rule that keeps a team out of the situation two slides back, stated once and applied without exception.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Where the commits are</th>
      <th>What to do</th>
      <th>Why</th>
    </tr></thead>
    <tbody>
      <tr><td>only on your machine</td><td>rebase freely</td><td>nobody can be holding a copy</td></tr>
      <tr><td>pushed to your own branch</td><td>rebase, force-with-lease</td><td>only you build on it</td></tr>
      <tr><td>pushed to a shared branch</td><td>merge, never rebase</td><td>others have the originals</td></tr>
      <tr><td>main, ever</td><td>merge</td><td>everyone has the originals</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>Rebase before you push, merge after you have pushed. One sentence, and it covers every case in the table. Use <code>--force-with-lease</code> rather than <code>--force</code>, because it refuses if somebody else pushed while you were working.</p>
  </div>
</div>

<!--
Write this sentence on the board and leave it there for the rest of the course.
-->

---

<div class="slidi t-compare-two">
  <div class="slidi-box s-left_head">
  <p>Merge keeps the shape of what happened</p>
  </div>
  <div class="slidi-box s-left">
  <p>The record shows two people worked at once, and when their work came together.</p>
  <p>Nothing is rewritten, so a commit you have seen never changes under you.</p>
  <p>The cost is a history that is a graph rather than a list, which is harder to read and to bisect.</p>
  </div>
  <div class="slidi-box s-right_head">
  <p>Rebase keeps the shape you wish had happened</p>
  </div>
  <div class="slidi-box s-right">
  <p>The record is a straight line, each commit applied to the one before it, easy to read and to bisect.</p>
  <p>The cost is that commits are rewritten, so it is only safe while you are the only person holding them.</p>
  </div>
</div>

<!--
Do not declare a winner. Say the team picks one, writes it down, and stops arguing a
bout it.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/integration-manager.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Which one your team uses is a policy, decided once and written in the contributing guide, not chosen per pull request.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 5-2</div>
</div>

<!--
Connect back: this is the same graph, with a social convention about who moves which
 pointer. In the integration-manager pattern here, contributors push to their own pu
blic copies and one person merges. The rule about rebasing before pushing is what ma
kes those copies safe to rebase.
-->

---

<div class="slidi t-section-open">
  <div class="slidi-box s-header"><div class="slidi-header">A conflict is git refusing to guess</div></div>
  <div class="slidi-box s-lede z-lede">
  <p>It is not an error, and nothing is broken. Two people changed the same lines and git will not pick.</p>
  </div>
</div>

<!--
Set the tone here. Beginners read the word conflict as damage and start deleting thi
ngs.
-->

---

<div class="slidi t-code-full">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="python"><code><span class='cl'>def timeout_seconds():</span>
  <span class='cl'>&lt;&lt;&lt;&lt;&lt;&lt;&lt; HEAD</span>
  <span class='cl'>    return 30</span>
  <span class='cl'>=======</span>
  <span class='cl'>    return 60</span>
  <span class='cl'>&gt;&gt;&gt;&gt;&gt;&gt;&gt; feat/slower-retries</span></code></pre>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Everything between <code>&lt;&lt;&lt;&lt;&lt;&lt;&lt;</code> and <code>=======</code> is what is on the branch you are standing on. Everything from <code>=======</code> to <code>&gt;&gt;&gt;&gt;&gt;&gt;&gt;</code> is what is coming in, and the name after the arrows tells you where from.</p>
  <p>The markers are ordinary text that git wrote into your file. Your job is to make the file correct and delete all three lines.</p>
  </div>
</div>

<!--
Say the markers are text, not a special mode. People think they are in some state th
ey have to escape.
-->

---

<div class="slidi t-code-trace">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git merge feat/slower-retries</span>
  <span class='cl'>Auto-merging src/config.py</span>
  <span class='cl'>CONFLICT (content): Merge conflict in src/config.py</span>
  <span class='cl'>Automatic merge failed; fix conflicts and commit.</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'># edit src/config.py, delete the markers</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git add src/config.py</span>
  <span class='cl'>$ git commit</span>
  <span class='cl'>[main 8f2a1c9] Merge branch 'feat/slower-retries'</span></code></pre>
  </div>
  <div class="slidi-box s-trace">
  <p>Four steps, always the same.</p>
  <p>Read the markers. Edit the file. <code>add</code> the file, which is how you tell git you decided. Commit.</p>
  </div>
  <div class="slidi-box s-note z-note">
  <p><code>git add</code> on a conflicted file means resolved. That is the only thing about this procedure that is not obvious from the output.</p>
  </div>
</div>

<!--
The add-means-resolved step is the one people miss. Say it twice.
-->

---

<div class="slidi t-code-full">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git status</span>
  <span class='cl'>On branch main</span>
  <span class='cl'>You have unmerged paths.</span>
  <span class='cl'>  (fix conflicts and run "git commit")</span>
  <span class='cl'>  (use "git merge --abort" to abort the merge)</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>Unmerged paths:</span>
  <span class='cl'>  (use "git add &lt;file&gt;..." to mark resolution)</span>
  <span class='cl'>        both modified:   src/config.py</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>no changes added to commit</span></code></pre>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Status during a conflict lists exactly which files are unresolved and prints the two commands that end the situation. There is never a need to guess how far through you are.</p>
  </div>
</div>

<!--
Run status after every step during a conflict. It is the map.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>The conflict is in package-lock.json, four thousand lines of generated dependency resolution, and both sides changed hundreds of them.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Approach</th>
      <th>Result</th>
    </tr></thead>
    <tbody>
      <tr><td>read the markers and merge by hand</td><td>hours, and a lockfile that resolves to nothing valid</td></tr>
      <tr><td>take theirs</td><td>your new dependency disappears</td></tr>
      <tr><td>take yours</td><td>their new dependency disappears</td></tr>
      <tr><td>delete it and regenerate</td><td>correct, and takes one command</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>A generated file is not resolved, it is regenerated. Check out either side, run the tool that produces it, and commit the output. The same reasoning applies to any build artifact that reached the repository.</p>
  </div>
</div>

<!--
This is the one conflict beginners genuinely cannot solve by reading, and the answer
 is to stop reading.
-->

---

<div class="slidi t-code-trace">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git merge --abort</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git status</span>
  <span class='cl'>On branch main</span>
  <span class='cl'>nothing to commit, working tree clean</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'># and for a rebase that went wrong</span>
  <span class='cl'>$ git rebase --abort</span></code></pre>
  </div>
  <div class="slidi-box s-trace">
  <p>There is a way out of every half-finished operation.</p>
  <p>Abort restores the state you were in before you started, exactly.</p>
  <p>Nothing is lost by trying.</p>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Knowing the abort exists is what makes it reasonable to attempt a merge you are unsure about.</p>
  </div>
</div>

<!--
End the section here, on the exit. It is the antidote to the fear the word conflict 
creates.
-->

---

<div class="slidi t-section-open">
  <div class="slidi-box s-header"><div class="slidi-header">History is only worth keeping if you can question it</div></div>
  <div class="slidi-box s-lede z-lede">
  <p>Four commands, and the last one will find you a bug somebody introduced three years ago.</p>
  </div>
</div>

<!--
Frame this as debugging, not archaeology. It is the section that pays for the other 
seven.
-->

---

<div class="slidi t-code-full">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git log --oneline --graph --all --decorate</span>
  <span class='cl'>*   8f2a1c9 (HEAD -&gt; main) Merge branch 'feat/csv-export'</span>
  <span class='cl'>|\</span>
  <span class='cl'>| * 3b91de4 (feat/csv-export) Quote fields containing commas</span>
  <span class='cl'>| * a7c0f22 Write the header row from the schema</span>
  <span class='cl'>* | 5d18ba0 (origin/main) Fix the off-by-one in the range check</span>
  <span class='cl'>|/</span>
  <span class='cl'>* 91b2c8d Add the parser skeleton</span></code></pre>
  </div>
  <div class="slidi-box s-note z-note">
  <p>The graph on the left is the same picture from idea four, drawn in characters. The fork, the two lines, and the merge that joins them are all visible.</p>
  </div>
</div>

<!--
Have them run this in a real repository now. It is the moment the diagrams and the t
ool become one thing.
-->

---

<div class="slidi t-table-lede">
  <div class="slidi-box s-lede">
  <p>Four flags turn git log from a list into the picture you have been drawing all morning.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Flag</th>
      <th>What it changes</th>
      <th>Why you want it</th>
    </tr></thead>
    <tbody>
      <tr><td>--oneline</td><td>one commit per line</td><td>a screen holds forty commits, not four</td></tr>
      <tr><td>--graph</td><td>draws the parent edges</td><td>you see branches and merges</td></tr>
      <tr><td>--all</td><td>all branches, not the current one alone</td><td>otherwise you see one line and conclude it is linear</td></tr>
      <tr><td>--decorate</td><td>shows branch and tag names</td><td>you learn where the pointers are</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Learn them as one string rather than four flags. Put it in an alias and you will use it twenty times a day.</p>
  </div>
</div>

<!--
Give them the alias: git config --global alias.lg "log --oneline --graph --all --dec
orate".
-->

---

<div class="slidi t-code-trace">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="diff"><code><span class='cl'>$ git diff</span>
  <span class='cl'>diff --git a/src/parser.py b/src/parser.py</span>
  <span class='cl'>index 2a1f9c3..8b40e17 100644</span>
  <span class='cl'>--- a/src/parser.py</span>
  <span class='cl'>+++ b/src/parser.py</span>
  <span class='cl'>@@ -14,7 +14,7 @@ def parse(row):</span>
  <span class='cl'>-    return row[:n]</span>
  <span class='cl'>+    return row[:n + 1]</span></code></pre>
  </div>
  <div class="slidi-box s-trace">
  <p>Plain <code>diff</code> shows what you have changed and have not staged.</p>
  <p>It answers: what would I lose if I discarded my edits right now?</p>
  </div>
  <div class="slidi-box s-note z-note">
  <p>The <code>@@</code> line gives the line numbers and the enclosing function, which is usually enough context to know what you were doing.</p>
  </div>
</div>

<!--
Say which question each of the three diffs answers. That framing is what makes them 
stick.
-->

---

<div class="slidi t-code-trace">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="diff"><code><span class='cl'>$ git diff --staged</span>
  <span class='cl'>diff --git a/README.md b/README.md</span>
  <span class='cl'>index 91b2c8d..d9f2ff4 100644</span>
  <span class='cl'>--- a/README.md</span>
  <span class='cl'>+++ b/README.md</span>
  <span class='cl'>@@ -1,3 +1,5 @@</span>
  <span class='cl'> # parser</span>
  <span class='cl'>+</span>
  <span class='cl'>+Reads fixed-width records.</span></code></pre>
  </div>
  <div class="slidi-box s-trace">
  <p><code>--staged</code> shows what is in the staging area.</p>
  <p>It answers: what exactly am I about to commit?</p>
  <p>Run it before every commit and your history improves immediately.</p>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Also spelled <code>--cached</code>. The two are the same flag and you will meet both in older answers.</p>
  </div>
</div>

<!--
Recommend this as a habit: diff --staged, then commit. It catches the debugging prin
t you forgot.
-->

---

<div class="slidi t-code-trace">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git diff HEAD~3</span>
  <span class='cl'># everything that changed in the last three commits</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git diff main..feat/csv-export</span>
  <span class='cl'># what the branch adds, compared to main</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git diff --stat HEAD~10</span>
  <span class='cl'> src/parser.py   | 42 ++++++++---</span>
  <span class='cl'> tests/test_parser.py | 18 +++++</span>
  <span class='cl'> 2 files changed, 53 insertions(+), 7 deletions(-)</span></code></pre>
  </div>
  <div class="slidi-box s-trace">
  <p>Give diff any two points and it compares them.</p>
  <p><code>HEAD~3</code> means three commits back along the first parent.</p>
  <p><code>--stat</code> gives the shape of a change before you read it.</p>
  </div>
  <div class="slidi-box s-note z-note">
  <p><code>--stat</code> first, then the full diff for the files that look surprising. Reading a large diff top to bottom is how you miss things.</p>
  </div>
</div>

<!--
The stat-then-read habit is what separates people who review code well from people w
ho scroll.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/double-dot.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p><code>main..feature</code> means the commits reachable from feature but not from main, which is what the branch adds.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 7-1</div>
</div>

<!--
Two dots is the one they will use daily. Three dots is worth recognising when they s
ee it in tooling. `main...feature` with three dots means the commits in either but n
ot both, which is how the two have diverged. The difference matters most when you ar
e asking what a pull request contains.
-->

---

<div class="slidi t-code-full">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git blame -L 40,44 src/parser.py</span>
  <span class='cl'>5d18ba01 (Sara Ali    2024-11-02 16:41:09 +0400 40)  n = width - 1</span>
  <span class='cl'>91b2c8de (Abdulrahman 2023-04-18 09:12:55 +0400 41)  if n &lt; 0:</span>
  <span class='cl'>91b2c8de (Abdulrahman 2023-04-18 09:12:55 +0400 42)      raise ValueError</span>
  <span class='cl'>5d18ba01 (Sara Ali    2024-11-02 16:41:09 +0400 43)  return row[:n + 1]</span></code></pre>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Every line gets the commit that last touched it, its author and its date. <code>-L</code> restricts it to a range so you are not reading a whole file.</p>
  <p>The commit id is the useful part: take it to <code>git show</code> and read the message, which is where the reason lives.</p>
  </div>
</div>

<!--
Warn them off using blame to assign fault. Its value is that it gets you to a commit
 message.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>A test that passed last month fails today. Nobody remembers touching that area, and the diff since then is four hundred commits.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Step</th>
      <th>Command</th>
      <th>What it gives you</th>
    </tr></thead>
    <tbody>
      <tr><td>find when the string appeared</td><td>git log -S 'width - 1' --oneline</td><td>the commits that added or removed it</td></tr>
      <tr><td>read the change</td><td>git show 5d18ba0</td><td>the diff and the message</td></tr>
      <tr><td>confirm it is the cause</td><td>git bisect start / good / bad</td><td>the exact commit, in log2(400) steps</td></tr>
      <tr><td>see who to ask</td><td>git blame -L 40,44 src/parser.py</td><td>a name and a date</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>Nine commits of bisecting to search four hundred. This only works because every commit is a complete snapshot that can be checked out and tested, which is where idea one comes back.</p>
  </div>
</div>

<!--
This is the reality slide for the section. If they take one workflow away, make it l
og -S then bisect.
-->

---

<div class="slidi t-code-full">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git bisect start</span>
  <span class='cl'>$ git bisect bad                 # the current commit fails</span>
  <span class='cl'>$ git bisect good v2.3.0         # this tag passed</span>
  <span class='cl'>Bisecting: 203 revisions left to test after this (roughly 8 steps)</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git bisect run pytest tests/test_parser.py</span>
  <span class='cl'>...</span>
  <span class='cl'>5d18ba01 is the first bad commit</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git bisect reset               # always, when you are done</span></code></pre>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Given a command that exits non-zero on failure, <code>bisect run</code> does the whole search without you. Eight checkouts, eight test runs, one answer, and you were not present for any of it.</p>
  </div>
</div>

<!--
Stress bisect reset. People leave a repository in a bisecting state and then wonder 
why HEAD is detached.
-->

---

<div class="slidi t-section-open">
  <div class="slidi-box s-header"><div class="slidi-header">Almost nothing in git is actually lost</div></div>
  <div class="slidi-box s-lede z-lede">
  <p>Fear of git is fear of losing work. This section is about why that fear is mostly unfounded.</p>
  </div>
</div>

<!--
Say this section is the one that makes them willing to experiment, which is how they
 will actually learn the rest.
-->

---

<div class="slidi t-code-full">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git stash</span>
  <span class='cl'>Saved working directory and</span>
  <span class='cl'>index state WIP on main: 8f2a1c9</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git switch main &amp;&amp; git pull</span>
  <span class='cl'>$ git switch feat/csv-export</span>
  <span class='cl'>$ git stash pop</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>Changes not staged for commit:</span>
  <span class='cl'>    modified: src/exporter.py</span></code></pre>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Stash takes your uncommitted changes off the working tree and keeps them; <code>pop</code> puts them back and forgets the stash, <code>apply</code> puts them back and keeps it.</p>
  <p>Use it when git refuses to switch branches because you have changes it would have to overwrite, which is the error from idea three.</p>
  </div>
</div>

<!--
Warn that a stash is easy to forget. git stash list, and clean it out weekly.
-->

---

<div class="slidi t-code-trace">
  <div class="slidi-box s-code">
  <pre class="slidi-code" data-lang="bash"><code><span class='cl'>$ git log --oneline feat/big-refactor</span>
  <span class='cl'>c4f8e21 Rename everything</span>
  <span class='cl'>9a2b7f0 Fix the timezone bug          &lt;- only this one</span>
  <span class='cl'>1e5d3c8 Start the refactor</span>
  <span class='cl'>&nbsp;</span>
  <span class='cl'>$ git switch main</span>
  <span class='cl'>$ git cherry-pick 9a2b7f0</span>
  <span class='cl'>[main 2d7a1f4] Fix the timezone bug</span></code></pre>
  </div>
  <div class="slidi-box s-trace">
  <p>Cherry-pick copies the changes from one commit onto the branch you are standing on.</p>
  <p>The result is a new commit with a new identity, the same way rebase produces copies.</p>
  </div>
  <div class="slidi-box s-note z-note">
  <p>The honest use is a bug fix trapped on a branch that is not ready. Picking commits routinely means the branches were wrong.</p>
  </div>
</div>

<!--
Mention that a cherry-picked commit merged later can look like a duplicate. Usually 
harmless, occasionally confusing.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/reset-start.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Reset moves the current branch pointer to a different commit.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 7-4</div>
</div>

<!--
Set up the next three slides as one figure changing. Do not let them read the flags 
as unrelated options. That is the whole of what it does; the flag decides how much o
f the staging area and working tree come along. Three flags, three distances travell
ed, and only the last one can cost you work.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/reset-soft.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p><code>--soft</code> moves the branch pointer and stops.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 7-6</div>
</div>

<!--
Give the squash recipe explicitly. It is the most useful thing in this section for a
 beginner. Your staging area and working tree are untouched, so everything from the 
commits you moved past is now staged and waiting. This is how you combine the last t
hree commits into one: reset soft to three back, then commit.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/reset-mixed.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p><code>--mixed</code> is the default.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 7-7</div>
</div>

<!--
Mixed being the default is worth saying, because bare `git reset` appears in a lot o
f advice with no flag. It moves the pointer and also resets the staging area, so the
 changes are still in your files but no longer staged. This is what `git reset HEAD 
<file>` was doing when you unstaged something, before `git restore --staged` existed
.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/reset-hard.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p><code>--hard</code> moves the pointer, resets the staging area, and overwrites your working tree to match.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 7-8</div>
</div>

<!--
Be blunt. Committed work survives hard reset via reflog; uncommitted work does not s
urvive anything. This is the one command in git that can destroy work outright, beca
use uncommitted changes were never in the object store and there is nothing to recov
er them from.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/undomerge-revert.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Revert takes an existing commit, works out the opposite of its changes, and records that as a new commit on top.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 7-11</div>
</div>

<!--
Revert is the socially safe undo. Reset is the private one. Nothing is rewritten and
 nothing disappears. The mistake stays in the history and so does the correction, wh
ich is exactly what you want on a branch other people have.
-->

---

<div class="slidi t-compare-two">
  <div class="slidi-box s-left_head">
  <p>Reset, for mistakes nobody has seen</p>
  </div>
  <div class="slidi-box s-left">
  <p>Rewrites where your branch points, so the commits you moved past vanish from the branch.</p>
  <p>Safe while the commits are only on your machine. If you have pushed them, resetting means force-pushing, and everyone holding the originals gets the duplicate-history problem from idea four.</p>
  </div>
  <div class="slidi-box s-right_head">
  <p>Revert, for mistakes that are published</p>
  </div>
  <div class="slidi-box s-right">
  <p>Adds a commit rather than removing one, so anybody who already fetched is unaffected.</p>
  <p>The history is longer and completely honest. On main this is almost always the right answer.</p>
  </div>
</div>

<!--
Same rule as rebase versus merge, and worth saying so: private history can be rewrit
ten, published history is appended to.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>You deleted a branch an hour ago, having decided the work was wrong, and have now decided it was not.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Step</th>
      <th>Command</th>
      <th>Result</th>
    </tr></thead>
    <tbody>
      <tr><td>find HEAD's history</td><td>git reflog</td><td>every position, timestamped</td></tr>
      <tr><td>spot the commit</td><td>HEAD@{14}: Rename everything</td><td>the deleted branch tip</td></tr>
      <tr><td>put a branch on it</td><td>git switch -c old-name c4f8e21</td><td>the branch is back</td></tr>
      <tr><td>confirm</td><td>git log --oneline</td><td>every commit is there</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>The commits were never deleted. Deleting a branch removed the pointer, and the objects stay until garbage collection, which by default leaves unreferenced objects alone for ninety days. Reflog is the log of pointer moves.</p>
  </div>
</div>

<!--
This is the slide that ends the fear. Reflog is local and only covers your own machi
ne, which is worth saying.
-->

---

<div class="slidi t-table-lede">
  <div class="slidi-box s-lede">
  <p>The whole toolkit, sorted by how much damage it can do.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Command</th>
      <th>Rewrites history</th>
      <th>Can lose work</th>
    </tr></thead>
    <tbody>
      <tr><td>git stash</td><td>no</td><td>no</td></tr>
      <tr><td>git revert</td><td>no</td><td>no</td></tr>
      <tr><td>git cherry-pick</td><td>no</td><td>no</td></tr>
      <tr><td>git reset --soft</td><td>yes, locally</td><td>no</td></tr>
      <tr><td>git reset --mixed</td><td>yes, locally</td><td>no</td></tr>
      <tr><td>git reset --hard</td><td>yes, locally</td><td>yes</td></tr>
      <tr><td>git push --force</td><td>yes, for everyone</td><td>yes, theirs</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Read the last column. Two commands in the whole toolkit can destroy something, and both of them say so in their name.</p>
  </div>
</div>

<!--
Close the section on this table. It is the summary they will photograph.
-->

---

<div class="slidi t-section-open-figure">
  <div class="slidi-box s-header"><div class="slidi-header">GitHub adds a social protocol on top of the graph</div></div>
  <div class="slidi-box s-figure a-center">
  <img src="/figs/centralized.png" alt=""/>
  </div>
  <div class="slidi-box s-lede">
  <p>Git does not know what a pull request is. Everything in this section is convention, not mechanism.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 5-1</div>
</div>

<!--
Worth saying plainly. People conflate the two for years, and it makes GitHub outages
 feel like git outages.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/local.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>A remote is a name for somebody else's copy. <code>origin</code> is the default name for the one you cloned, and it carries no authority.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 5-1</div>
</div>

<!--
Say origin is a nickname, not a role. Beginners treat it as the master copy.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/remote-branches-1.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>When you clone, git records where their branches were at that moment as remote-tracking branches, written <code>origin/main</code>.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-22</div>
</div>

<!--
This is the single most misunderstood object in git. origin/main is local. That is a
 local pointer holding your last known position of their branch. It updates only whe
n you fetch, so it can be days stale and git will not warn you.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/remote-branches-2.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>You commit locally and your <code>main</code> moves ahead.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-23</div>
</div>

<!--
Point at each of the three. The picture explains 'your branch is ahead by 1 commit' 
better than the message does. Meanwhile someone pushes to the server and their branc
h moves too. Your `origin/main` has not moved, because nothing on your machine has s
poken to the server. All three pointers now disagree, and none of them is wrong.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/remote-branches-3.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p><code>git fetch origin</code> moves <code>origin/main</code> to where the server actually is.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 3-24</div>
</div>

<!--
Fetch then log then merge. Three commands, no surprises. This is the habit to leave 
them with. Your own `main` does not move and your files do not change. Now `git log 
main..origin/main` tells you exactly what you are about to merge, before you merge i
t.
-->

---

<div class="slidi t-figure-left">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/forkbutton.png" alt=""/>
  </div>
  <div class="slidi-box s-note z-note">
  <p>A fork is a copy of the repository on the server, under your account, that you are allowed to push to.</p>
  <p>It exists because you cannot push to a repository you do not have write access to.</p>
  <p>Inside a team with write access, you branch instead.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, fig. 6-1</div>
</div>

<!--
Clarify when to fork and when to branch. Beginners fork their own team's repository 
and confuse everyone.
-->

---

<div class="slidi t-table-full">
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Step</th>
      <th>Where it happens</th>
      <th>Command or action</th>
    </tr></thead>
    <tbody>
      <tr><td>fork</td><td>GitHub</td><td>the Fork button, once per project</td></tr>
      <tr><td>clone</td><td>your machine</td><td>git clone &lt;your fork url&gt;</td></tr>
      <tr><td>branch</td><td>your machine</td><td>git switch -c fix/typo-in-readme</td></tr>
      <tr><td>commit</td><td>your machine</td><td>git add, git commit</td></tr>
      <tr><td>push</td><td>to your fork</td><td>git push -u origin fix/typo-in-readme</td></tr>
      <tr><td>pull request</td><td>GitHub</td><td>compare your branch to their main</td></tr>
      <tr><td>review</td><td>GitHub</td><td>they comment, you push more commits</td></tr>
      <tr><td>merge</td><td>GitHub</td><td>a maintainer presses the button</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Eight steps, and only four of them are git. The rest is a website agreeing to run the merge for you.</p>
  </div>
</div>

<!--
Count the git steps out loud. It reinforces that the protocol is a layer on top.
-->

---

<div class="slidi t-prose-single">
  <div class="slidi-box s-body">
  <p>A pull request names two branches: the one you want merged and the one you want it merged into. Everything else on the page is conversation attached to that pair.</p>
  <p>It is not a git object and git has never heard of it. Delete the branch and the pull request is still there, because it is a row in GitHub's database that happens to reference a branch name.</p>
  <p>This is why a pull request survives a force-push, why it updates itself when you push again, and why moving a project off GitHub takes the commits with it and leaves the discussion behind.</p>
  </div>
</div>

<!--
Say plainly that git does not know what a pull request is. People conflate the two f
or years and it makes a GitHub outage feel like a git outage.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/blink-03-pull-request-open.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>The title and description are read by every reviewer and by everyone who finds this change in three years.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, ch. 6</div>
</div>

<!--
Green tick fatigue is real. Say explicitly that mergeable and correct are unrelated.
 The same rules as a commit message apply: what you were trying to do, and why. `Abl
e to merge` means GitHub could fast-forward or merge cleanly right now. It is not a 
statement about whether the code is correct.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>You open your first pull request to a project you do not maintain and a red cross appears within ninety seconds.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>What it means</th>
      <th>What it does not mean</th>
    </tr></thead>
    <tbody>
      <tr><td>a job ran your branch, something failed</td><td>the maintainers rejected you</td></tr>
      <tr><td>the log names the test and the line</td><td>you have broken the project</td></tr>
      <tr><td>main is untouched; your commits are not on it</td><td>close it and start again</td></tr>
      <tr><td>push a fix to the same branch</td><td>open a second pull request</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>A red cross is information, not a verdict. The branch is what keeps main safe while you work it out, which is the entire reason branches exist.</p>
  </div>
</div>

<!--
New contributors read a red cross as rejection and close the pull request, which thr
ows away the review. Show the log for a failing check if you have one to hand.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/pr-02-merge-fix.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>Fix it on the same branch and push again: the pull request updates itself.</p>
  </div>
  <div class="slidi-refs">Chacon and Straub, Pro Git 2nd ed., CC BY-NC-SA 3.0, ch. 6</div>
</div>

<!--
A pull request points at a branch, not at a set of commits, so the checks re-run on 
the new tip. There is no need to close it and open another, and doing so throws away
 the review conversation. Connect it back to pointers explicitly: this is the same p
ointer-versus-node distinction from idea three, wearing a web interface.
-->

---

<div class="slidi t-compare-two">
  <div class="slidi-box s-left_head">
  <p>Three buttons, three histories</p>
  </div>
  <div class="slidi-box s-left">
  <p>Create a merge commit: your commits land, plus a two-parent commit recording that the branch existed.</p>
  <p>Squash and merge: one new commit containing everything, and your individual commits do not land at all.</p>
  <p>Rebase and merge: your commits are replayed onto main, with no merge commit.</p>
  </div>
  <div class="slidi-box s-right_head">
  <p>Which one to press</p>
  </div>
  <div class="slidi-box s-right">
  <p>Squash when the branch is one logical change made over twenty messy commits, which is most pull requests.</p>
  <p>Merge when the individual commits are worth keeping and the branch was long.</p>
  <p>Rebase when you want a linear history and every commit already stands alone. Whatever you choose, choose it once for the project, not per pull request.</p>
  </div>
</div>

<!--
Most teams should default to squash and stop thinking about it.
-->

---

<div class="slidi t-table-lede">
  <div class="slidi-box s-lede">
  <p>Five small repositories this week, then one push a day for a year.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Repository</th>
      <th>What it proves you can do</th>
    </tr></thead>
    <tbody>
      <tr><td>dotfiles</td><td>init, commit, push, and a .gitignore that matters</td></tr>
      <tr><td>a script you already wrote</td><td>adding history to something that had none</td></tr>
      <tr><td>a fork of a project you use</td><td>fork, branch, pull request, review</td></tr>
      <tr><td>notes from this course</td><td>a commit a day, and readable messages</td></tr>
      <tr><td>a deliberate disaster</td><td>conflict, reset --hard, reflog recovery</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-note z-note">
  <p>The fifth one is the one that matters. Break a repository on purpose, where nothing is at stake, and recover it.</p>
  </div>
</div>

<!--
Insist on the deliberate disaster. It is the difference between knowing git and bein
g fluent in it.
-->

---

<div class="slidi t-quote-source">
  <div class="slidi-box s-quote">
  <Tweet name="Pro Git" handle="Chacon and Straub" date="2nd edition, ch. 1" url="https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F">Git thinks of its data more like a series of snapshots of a miniature filesystem.</Tweet>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Worth rereading after two days of commands. Everything in this course was a consequence of that sentence, and the sentence is on page one of a book you can read for nothing.</p>
  </div>
</div>

<!--
Point them at the book. It is free, it is the source of every figure in this deck, a
nd it is better than any tutorial they will find by searching.
-->

---

<div class="slidi t-closing">
  <div class="slidi-box s-header"><div class="slidi-header">Every command adds a node or moves a pointer</div></div>
  <div class="slidi-box s-body">
  <p>If a git command ever surprises you, draw the graph before and after. The surprise is always in the pointers.</p>
  </div>
</div>

<!--
End on the sentence from slide two. Do not summarise; the room has had enough summar
y. Say it once and stop.
-->
