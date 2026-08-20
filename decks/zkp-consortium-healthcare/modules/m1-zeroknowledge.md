# An identification protocol makes the verifier store something derived from the secret

<div class="fig-full"><img src="/figs/id-protocol.png" alt=""/></div>

<div class="fig-note-under">
    <p>The prover holds a secret; the verifier holds a value derived from it and checks
    the response against that value. Whatever the verifier stores is what breaches.</p>
    <p>Hashing at rest does not change the picture, because in a password protocol the
    plaintext crossed the wire in order to reach the hash function.</p>
  </div>


<div class="refs">Boneh &amp; Shoup, <i>A Graduate Course in Applied Cryptography</i>, Fig. 18.1.</div>

<!--
SPOKEN, not on the slide:
A zero-knowledge proof of knowledge changes exactly one thing about this diagram: th
e verifier ends the interaction as convinced as before and holding nothing it could 
leak, lose or be compelled to produce. Everything in the next twenty slides is machi
nery for achieving that, and none of it is encryption.

Say "none of it is encryption" plainly. The most common misconception in a mixed audience
is that a ZKP is a clever cipher. It is a protocol, and the secret never moves.
-->

---

# Three properties, defined together because they trade against each other

$$\text{Completeness:}\quad \Pr\big[\langle P(w),V\rangle(x)=\text{accept}\big]=1 \qquad \forall (x,w)\in R$$

$$\text{Soundness:}\quad \Pr\big[\langle P^{*},V\rangle(x)=\text{accept}\big]\le\varepsilon \qquad \forall x\notin L$$

$$\text{Zero knowledge:}\quad \exists\,S \text{ p.p.t. } : \ S(x)\ \approx_c\ \langle P(w),V\rangle(x)$$

<div class="fig-row withtable" style="margin-top:10px">
  <div class="fig-note" style="max-width:47%">
    <p><span class="k-mono">x</span> the public statement · <span class="k-mono">w</span>
    the witness · <span class="k-mono">R</span> the relation ·
    <span class="k-mono">P*</span> any cheating prover, including one with unbounded
    cunning · <span class="k-mono">ε</span> the soundness error ·
    <span class="k-mono">S</span> the simulator.</p>
  </div>
  <div class="fig-note">
    <p>Soundness error is not zero and is not meant to be. A cheating prover who guesses
    well enough succeeds, and the design job is to price that probability, not to
    eliminate it.</p>
  </div>
</div>

| Independent rounds | Soundness error | Honest prover cost |
|---|---|---|
| 1 | 1/2 | 1 unit |
| 20 | 1 in 1,048,576 | 20 units |
| 40 | 1 in 1,099,511,627,776 | 40 units |

<!--
Both columns of the table matter. Repetition buys soundness and costs the honest party
linearly, which is precisely why non-interactive constructions with negligible error in a
single message became commercially interesting.
-->

---

# Schnorr's protocol hides the witness behind one fresh random value

<div class="fig-row">
  <figure><img src="/figs/schnorr.png" alt=""/></figure>
  <div class="fig-note">
    <p>Public <Kt f="y = g^{x}"/>, secret <span class="k-mono">x</span>,
    fresh <span class="k-mono">r</span> per proof.</p>
    <p><Kt f="t = g^{r}"/> commits before the challenge exists.
    <span class="k-mono">c</span> arrives afterwards.
    <Kt f="z = r + cx"/> answers.</p>
    <p>Verification: <Kt f="g^{z} = t\cdot y^{c}"/>, since
    <Kt f="g^{r+cx} = g^{r}\cdot (g^{x})^{c}"/>.</p>
  </div>
</div>

<p>The witness appears in <span class="k-mono">z</span> only in the sum
<span class="k-mono">r + cx</span>. Because <span class="k-mono">r</span> is uniform and
never revealed, <span class="k-mono">z</span> is uniform, and a verifier holding
<span class="k-mono">c</span> and <span class="k-mono">z</span> has one equation in two
unknowns. Reusing <span class="k-mono">r</span> across two proofs gives it two equations,
and two equations in two unknowns solve: this is the failure that has repeatedly extracted
signing keys from production ECDSA implementations.</p>

<div class="refs">Boneh &amp; Shoup, Fig. 19.1: Schnorr's identification protocol.</div>

<!--
Bind the colour convention verbally now: x is the secret here, the issuer key in Module 3,
and the holder key in the break-glass module. Same letter, same role, deliberately.
-->

---

# Special soundness makes it a proof of knowledge

<div class="fig-full"><img src="/figs/sigma-exec.png" alt=""/></div>

<div class="fig-note-under">
    <p><span class="hl">Two accepting transcripts</span> on the <i>same</i> commitment with different challenges
    yield the witness outright:</p>
    <p><Kt f="z_1 = r + c_1x,\; z_2 = r + c_2x"/><br/><Kt f="\Rightarrow\; x = (z_1 - z_2)/(c_1 - c_2)"/></p>
    <p>An extractor that can rewind the prover therefore recovers <span class="k-mono">x</span>.
    A prover who convinces must know it.</p>
  </div>


<div class="refs">Boneh &amp; Shoup, Fig. 19.5: execution of a Sigma protocol.</div>

<!--
SPOKEN, not on the slide:
This two-line derivation is the operational content of the phrase "proof of knowledg
e", and it is routinely skipped in applied presentations. Without it, soundness says
 only that the statement is true; with it, soundness says that the party in front of
 you possesses the witness. For authentication that is the only version worth having
.

Do the subtraction on the board. It is two lines and it converts a phrase people repeat
into a mechanism they can reconstruct.
-->

---

# The simulator is also the attack on weak Fiat-Shamir

<div class="fig-row">
  <figure><img src="/figs/nizk-sim.png" alt=""/></figure>
  <div class="fig-note">
    <p>The simulator chooses <span class="k-mono">c</span> and <span class="k-mono">z</span>
    first, then solves <span class="k-mono">t = g^z·y^(−c)</span>. Its only privilege is
    control over ordering, not extra mathematical power.</p>
    <p>A transcript reproducible without the witness cannot contain the witness. That is a
    stronger statement than "obfuscated" and a simpler one.</p>
  </div>
</div>

<p>The same procedure is an attack when the challenge does not bind the commitment. With
<Kt f="c = H(\text{statement})"/> the challenge is knowable in advance, so a
prover runs the simulator and forges a transcript for any statement it likes. With
<Kt f="c = H(t\Vert \text{stmt}\Vert \text{nonce})"/> the commitment is fixed before the
challenge exists and the ordering cannot be walked back. Weak Fiat-Shamir has shipped in
deployed systems repeatedly, and the proof technique and the exploit are the same
procedure distinguished only by who controls the sequence.</p>

<div class="refs">Boneh &amp; Shoup, Fig. 20.2: the NIZK simulator for Fiat-Shamir.</div>

<!--
This is the most useful slide in the module for a systems audience: the security proof and
the vulnerability are one object. The nonce is what stops replay, which returns in Module 3.
-->

---

# Fiat-Shamir removes the live session

<div class="fig-full"><img src="/figs/fiat-shamir-3.png" alt=""/></div>

<div class="fig-note-under">
    <p>The verifier's random challenge is replaced by a hash of the transcript so far.
    Three messages collapse to one.</p>
    <p>An interactive protocol requires both parties online simultaneously. A hospital
    verifying a licence at 03:00 cannot depend on a licensing board being awake, so every
    construction after this point is non-interactive.</p>
  </div>


<div class="refs">Thaler, <i>Proofs, Arguments, and Zero-Knowledge</i>, Fig. 5.2: the transformation applied to a three-message protocol.</div>

<!--
SPOKEN, not on the slide:
Security moves into the random oracle model as a result, which is a real cost and wo
rth naming: the proof of soundness assumes the hash behaves like a random function, 
an assumption no concrete hash satisfies. It is accepted throughout deployed cryptog
raphy and it is an assumption rather than a theorem, in the same way the discrete lo
garithm hardness on the next slide is an assumption rather than a theorem.

Be honest about the random oracle model rather than gliding over it. An audience that
catches the elision stops trusting the rest.
-->

---

# Circuit proving cost scales with the computation; a presentation proof does not

<div class="fig-row">
  <figure><img src="/figs/proof-systems.png" alt=""/></figure>
  <div class="fig-note">
    <p>The axes carry the argument: prover time against the size of the statement being
    proved, rising for every general-purpose system on the plot.</p>
    <p>A credential scheme built on circuits inherits that curve, and a consortium that
    keeps adding schemas keeps climbing it.</p>
  </div>
</div>

<p>This is the quantitative form of the paper's Section V-A claim. A selective-disclosure
proof over a BBS+ signature is not a circuit-satisfiability proof: its structure is fixed
by the primitive and its cost grows only with the number of hidden attributes, which is
bounded by the schema and bounded at under ten. The comparison is not that circuits are bad;
it is that a general-purpose proof system is being asked to do a special-purpose job whose
special-purpose construction is cheaper by orders of magnitude.</p>

<div class="refs">Thaler, Fig. 3: apples-to-apples comparison of realized proof systems as a function of computation size.</div>

<!--
ASK THE ROOM: Why must the session nonce be inside the hash when the commitment already is?  The commitment stops forgery. What does the nonce stop that the commitment does not?

ASK THE ROOM: 

Do not overclaim against SNARKs. They buy arbitrary predicates, which BBS+ cannot express
alone, and that trade returns in the range-predicate section.
-->
