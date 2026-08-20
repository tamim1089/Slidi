# Four entity classes, one problem, four different issuers

<div class="fig-full"><img src="/figs/identity-model.png" alt=""/></div>

<div class="fig-note-under">
    <p>A trusted third party deploys the registry and every participant authenticates
    against it. The model is coherent inside one administrative domain and has no
    construction across several, because no authority spans a private insurer, a state
    licensing board and a hospital group.</p>
    <p>The four classes below share no issuer, no lifecycle and no hardware budget. They
    share only the requirement that a peer institution be able to check them.</p>
  </div>

| Class | Issued by | Verified by | Proven | Withheld |
|---|---|---|---|---|
| Patient | insurer | any facility | coverage | plan no. |
| Clinician | licensing board | any peer | specialty, status | licence no. |
| Device | manufacturer | ward gateway | firmware, cert | serial no. |
| Institution | governance body | any member | membership | architecture |

<div class="refs">Health-zkIDM, <i>Sensors</i> 22(20):7716, 2022, Fig. 2: the existing identity model.</div>

<!--
Walk the clinician row only; the rest are read. The load-bearing column is the last one:
what is withheld is the whole reason a signature over the vector is insufficient and a
selective-disclosure proof is required.
-->

---

# Issued once, verified at every encounter, and that asymmetry decides the primitive

<div class="fig-full"><img src="/figs/cred-flow.png" alt=""/></div>

<div class="fig-note-under">
    <p>Issuance is one event over a credential lifetime measured in years. Presentation
    happens at every clinical encounter, every shift handover, every device poll.</p>
    <p>A design that places cost at presentation time pays it on the high-frequency side of
    that ratio. Threshold issuance can afford to be expensive for exactly this reason. A
    presentation proof cannot.</p>
  </div>


<div class="refs">Flow of credential issuance and presentation, verifiable-credential literature.</div>

<!--
SPOKEN, not on the slide:
The ledger stores decentralized identifiers, public keys, supported schema identifie
rs and status-list references. It stores no credential, no attribute value and no pr
oof, because a ledger is permanent and anything written to it is disclosed for as lo
ng as the chain exists. Encrypted data on a ledger is a bet that the cipher outlives
 the chain, and for paediatric or genomic records that bet runs for fifty years.

State the ratio out loud. One issuance against hundreds of presentations is what makes a
fixed-structure presentation proof correct and a per-presentation circuit-satisfiability
proof wrong.
-->

---

# The query is the leak

<div class="fig-row">
  <figure><img src="/figs/auth-seq.png" alt=""/></figure>
  <div class="fig-note">
    <p>The verifying institution contacts the issuing institution at authentication time.
    The protocol works, it is legally clean, and every hospital already runs it.</p>
    <p>It emits a record: <span class="k-mono hl">(verifier, subject, timestamp)</span>. That
    is metadata, and the query protocol cannot decline to produce it, because the query is
    the mechanism.</p>
  </div>
</div>

<p>Three harms follow without anyone behaving maliciously. A competitor institution infers
consultant moonlighting from repeated lookups. An insurer infers a patient transfer before
it is announced. A pattern of life accumulates against a named clinician in a log neither
party controls. The availability failure is separate and simpler: at 03:00 during an
outage, the issuing institution is a runtime dependency of the verifying one.</p>

<div class="refs">Health-zkIDM, Fig. 5: authentication sequence diagram.</div>

<!--
Name harms as instances rather than saying the word privacy. Deliver the availability
point last because it needs no argument; clinicians react to it immediately.
-->

---

# Minimum necessary is a legal requirement that policy cannot retrofit

<div class="fig-row">
  <figure><img src="/figs/hz-constraints.png" alt=""/></figure>
  <div class="fig-note">
    <p><b>45 CFR 164.502(b)</b> requires a covered entity to make reasonable efforts to
    use, disclose and request only the minimum necessary to accomplish the intended
    purpose.</p>
    <p><b>GDPR Art. 5(1)(c)</b> requires personal data to be adequate, relevant and limited
    to what is necessary for the purposes of processing.</p>
    <p>Different instruments, different scope. On this question they coincide.</p>
  </div>
</div>


<div class="refs">Health-zkIDM, Table 8: security constraints, condition and purpose.</div>

<!--
SPOKEN, not on the slide:
The clinician credential carries seven fields. A specialty and licence-status check 
needs two of them plus the status-list index. The remaining four are retained liabil
ity for the verifier and disclosed risk for the holder. No access-control policy lay
ered above the protocol can un-disclose a value the protocol already transmitted, wh
ich is why this has to be solved at the primitive and not in an authorization matrix
.

Quote the provisions; a compliance reviewer checks wording. The last sentence is the
argument: policy cannot repair over-disclosure that already occurred at the transport layer.
-->

---

# Entity authentication failure is measured in billions, and no cipher was broken

| June 2025 United States national health care fraud takedown | Charged figure |
|---|---|
| Defendants charged | 324 |
| Total intended loss alleged | $14.6bn |
| Operation Gold Rush, single transnational scheme | $10.6bn |
| Stolen identities used by that scheme | more than 1,000,000 |
| Medvi telehealth operation, claims reached | $401m |
| AI-generated clinician profile pages used | more than 800 |

<p>These are charging figures for alleged and intended loss, not adjudicated recovery, and
the caveat belongs in the table rather than in a footnote. The claim survives it, because
the mechanism in every one of these schemes was identity rather than cryptography. Provider
identities were asserted, and the checks that should have refused them were directory
lookups against a name and a national provider identifier.</p>

<p>A lookup confirms a record exists. An authentication confirms the presenting party holds
something only the legitimate holder could hold. Eight hundred generated profile pages are
what it costs to implement the first and report it as the second.</p>

<!--
Concede the charging-figure caveat before anyone raises it, then make the point that the
mechanism is unaffected by the eventual judgment.
-->

---

# The healthcare literature protects patients, not providers

<div class="fig-row">
  <figure><img src="/figs/healthcare-related.png" alt=""/></figure>
  <div class="fig-note">
    <p>Read the <i>Identity Authentication</i> and <i>Healthcare Scenarios</i> columns
    together. Patient-side privacy is well served; provider-side and institution-side
    authenticity is not.</p>
    <p>The systems that do address identity keep a trusted third party in the governance
    path, which is the model unavailable across independently governed members.</p>
  </div>
</div>

<p>The defensible version of the gap claim is narrow: healthcare zero-knowledge work is
dominated by patient data privacy, and entity authenticity for clinicians, devices and
institutions is thinly covered. The table supports that. A stronger claim about the whole
field would require a systematic review this talk has not performed, and stating the
boundary is cheaper than defending an overreach.</p>

<div class="refs">Health-zkIDM, Table 1: comparison of related proposals.</div>

<!--
ASK THE ROOM: Which of the four classes can a hospital verify today without contacting anyone?  Patient coverage. Clinician licence. Device firmware. Peer institution membership.

ASK THE ROOM: 

An overreaching novelty assertion is the fastest way to lose a reviewer who knows one
counterexample. The narrow version is sufficient for everything downstream.
-->

---

# What this talk has to establish

| What has to be established | Evidence it rests on |
|---|---|
| BBS+ is the right primitive on cost | schema cost table, and Thaler's prover-scaling comparison |
| The cost is quantifiable, not asserted | BLS12-381 operation table, ePrint 2023/602 |
| The design fails a Required HIPAA control | 45 CFR 164.312(a)(2)(ii) and 164.312(b) |

<p><b>One.</b> That BBS+ is the correct primitive for a consortium, argued on cost rather
than preference. Under a zk-SNARK-circuit construction a new credential schema costs a new
arithmetic circuit and, in most constructions, its own trusted setup. Under BBS+ it costs
agreement on a schema identifier string, because message generators are derived as
<Kt f="h_k = \mathrm{HashToG_1}(\texttt{schema-id}\Vert k)"/>. A presentation proof has fixed
structure independent of schema size; a circuit proof does not.</p>

<p><b>Two.</b> That the cost is quantifiable from published measurement rather than
asserted. Verification is two pairings plus one scalar multiplication per attribute. On
BLS12-381 that is 5.276 ms fixed plus 297.86 µs per attribute, and every downstream
decision, including device tiering, follows from those two numbers.</p>

<!--
SPOKEN, not on the slide:
Three. That the design as published cannot satisfy 45 CFR 164.312(a)(2)(ii), a Require
d implementation specification and not an Addressable one. Unlinkable presentation mea
ns no party retains the evidence needed to attribute an emergency access afterwards. T
hat is structural rather than an omission, and the final third of this talk is a const
ruction that closes it without surrendering the normal-path guarantee.

Three objectives in prose; the full competency list is in the handout. State the third and
let the first two be read, because the third is the one they have not heard before.
-->
