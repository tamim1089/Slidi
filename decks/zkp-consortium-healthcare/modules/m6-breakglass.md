# Two Required controls that this design cannot satisfy simultaneously

| Control | 45 CFR | Classification | Satisfiable here |
|---|---|---|---|
| Emergency access procedure | 164.312(a)(2)(ii) | Required | yes, grant the access |
| Audit controls | 164.312(b) | Required | no, the evidence is never collected |
| Minimum necessary | 164.502(b) | Required | yes, that is what the design is for |

<p><b>45 CFR 164.312(a)(2)(ii), Emergency Access Procedure.</b> "Establish (and implement
as needed) procedures for obtaining necessary electronic protected health information
during an emergency." Classified <span class="hl">Required</span>, not Addressable, so there is no
documented-alternative escape route: a covered entity implements it or is non-compliant.</p>

<p><b>45 CFR 164.312(b), Audit Controls.</b> "Implement hardware, software, and/or
procedural mechanisms that record and examine activity in information systems that contain
or use electronic protected health information." Also <span class="hl">Required</span>. Emergency access
must be logged and attributable to a person.</p>

<!--
ASK THE ROOM: Can a status list tell you who used a credential?  It records which bit was read. Is that the same thing?

ASK THE ROOM: 

SPOKEN, not on the slide:
The clinical scene is ordinary. A cardiologist with no psychiatric-records entitlement
 needs the psychiatric medication history of an unconscious patient, because the inter
action is fatal. The access rule is correct and the override must exist. Somebody has 
to be able to break the glass, and somebody has to answer for it afterwards. The first
 control is satisfiable: grant the access. The second is not, and it fails for a struc
tural reason rather than through an oversight. Unlinkable presentation means the verif
ier never learned who authenticated, so there is no evidence to log. The protocol guar
antees the absence of exactly the record the regulation requires. This is a compliance
 failure that blocks deployment, not a missing feature that could be added later, and 
as far as I can find nobody has published a cryptographic fix for it.

Be precise about which control fails. Emergency access is easy. Attribution is impossible,
and it is impossible by construction rather than by omission. That distinction is the whole
opening.
-->

---

# Both obvious fixes destroy something the design already bought

| Naive fix | What it costs | Why it fails |
|---|---|---|
| reveal identity when bg = 1 | the mode itself becomes a signal | chilling effect on a control meant to be used freely |
| appoint one trusted opener | reintroduces the single key removed at issuance | abuse needs no forgery; it is a relocation, not a fix |
| log at the verifier | nothing to log | selective disclosure means the identity was never seen |

<p><b>Reveal identity on emergency.</b> The choice of mode becomes a signal visible to the
verifier, and a clinician who invokes the override becomes permanently identifiable on a
record saying they used it. The documented consequence is a chilling effect on a control
whose entire purpose is to be used without hesitation: clinicians avoid the override because
invoking it invites investigation, and patients are harmed by the delay.</p>

<p><b>Appoint a single trusted opener.</b> This reintroduces exactly the shape that was
removed from issuance two modules ago. If one key with the power to mint credentials was
unacceptable, one key with the power to deanonymise every clinician in the consortium is
worse, because abusing it requires no forgery at all. Moving a single point of failure from
issuance to audit is a relocation, not a fix.</p>

<p>What the design needs is a third option: attribution that exists, that no single party
can exercise, that applies only to presentations where an emergency was actually invoked,
and that leaves normal traffic in exactly the state the previous modules established.</p>


<!--
The symmetry with the threshold-issuance argument is the reason this section belongs in
this paper and not in a generic one. Make the symmetry explicit.
-->

---

# The nearest published work opens credentials, but an authority starts it

<div class="fig-full"><img src="/figs/papr-issue.png" alt=""/></div>

<div class="fig-note-under">
    <p>PAPR is the closest cryptographic prior work and should be cited generously. An
    appointed authority requests deanonymisation on a public bulletin board, so mass
    surveillance becomes visible to auditors.</p>
    <p>It is <span class="hl">authority-initiated and retroactive</span>. It does not model
    an emergency the holder invokes, at presentation time, to obtain elevated access, and
    it is not tied to a disclosure policy.</p>
  </div>

<div class="refs">Brorsson, David, Gentile, Pagnin, Wagner, <i>PAPR: Publicly Auditable Privacy Revocation for Anonymous Credentials</i>, IACR ePrint 2023/137: issuance, showing and privacy revocation.</div>

<!--
Cite PAPR generously rather than minimally. The delta is narrow and specific, and a
reviewer who knows the paper will check whether it has been read or merely listed.
-->

---

# Nothing published conditions the opening on a holder-invoked emergency

| Prior work | Provides | Not this because |
|---|---|---|
| PAPR, ePrint 2023/137 | auditable authority-led opening | authority-led, retroactive |
| Traceable creds, ePrint 2025/126 | hardware-bound tracing | no emergency condition, no rate bound |
| LinkDID, arXiv:2307.14679 | verifier reports to issuer | a reporting path, not an access mode |
| Rate-limiting tokens | per-epoch usage bounds | not tied to emergency or escrow |
| Operational break-glass | elevated accounts, log review | no cryptographic privacy |

<p>Searched: IACR ePrint, arXiv, applied security. Not searched exhaustively: JAMIA and
IEEE JBHI, where a counterexample is most likely to sit.</p>

<!--
Stating the search boundary is what protects the contribution from a reviewer who knows
one paper the search missed.
-->

---

# Only the emergency path carries a sealed identity

<div class="fig-row">
  <figure><img src="/figs/cred-mgmt-revoc.png" alt=""/></figure>
  <div class="fig-note">
    <p><b>bg = 0.</b> Exactly the presentation proof of Module 3. No escrow, no extra field,
    no additional cost, byte-identical to what was already built.</p>
    <p><b>bg = 1.</b> Three objects: the ordinary disclosure proof
    <Kt f="\pi_{SD}"/>; a verifiable encryption
    <Kt f="C = \mathrm{VEnc}(pk_{audit}, m_{DID}; r)"/>; and a linking proof
    <Kt f="\pi_{link}"/> that the plaintext inside C is the same
    <Kt f="m_{DID}"/> the first proof vouches for.</p>
  </div>
</div>

<p>The linking proof uses a Pedersen commitment shared between the two relations, which is
the same composition pattern the range-predicate extension already introduced. No new
machinery enters the design, only a second use of a hinge that is already present.
Verifiable encryption of BBS+-signed messages is implemented today in the
<span class="k-mono">docknetwork/crypto</span> library, so this is buildable rather than
hypothetical, and verifiability is what makes the escrow an audit record rather than a
gesture: anyone can check the ciphertext is well formed and decryptable without decrypting
it.</p>


<div class="refs">Protocol for credential management and revocation, anonymous-credential literature: the structural analogue for a committee-held opening capability.</div>

<!--
SPOKEN, not on the slide:
The verifier grants elevated access when all three check out against the ledger-regi
stered audit key. It learns that an openable escrow exists and it learns no identity
. That is exactly what 164.312(b) requires: the record must be attributable, not att
ributable by the verifier. Opening requires a quorum of the same -of- committee that
 Section V-F already establishes for issuance, so no new trust assumption enters the
 system, and it opens one flagged presentation rather than a holder's history.

Without the linking proof the holder could seal an arbitrary value: a colleague's
identifier, or random bytes. That proof is what turns P2 into a guarantee.
-->

---

# Exceeding the rate limit deanonymises the holder with no authority involved

<div class="fig-row">
  <figure><img src="/figs/rate-limit-cmz.png" alt=""/></figure>
  <div class="fig-note">
    <p>Per epoch <span class="k-mono">e</span>, the holder's secret defines a degree-k
    polynomial whose constant term is that secret:</p>
    <p>Each invocation publishes one point <Kt f="(x_j, y_j)"/> with
    <Kt f="x_j"/> derived from the verifier's nonce, so the holder cannot
    reuse a point.</p>
  </div>
</div>

$$f(x)=sk_H+a_1x+\dots+a_kx^{k},\qquad a_i=H(sk_H\Vert e\Vert i)$$

<p>At <span class="k-mono">k</span> invocations or fewer the published shares are
information-theoretically independent of the secret, a guarantee that holds against an
adversary with unbounded time. At <Kt f="k+1"/>, anyone holding the shares
interpolates and recovers <Kt f="sk_H"/>. Coefficients derive from the
holder's own key rather than being chosen freshly, which stops the obvious evasion.</p>

<p>Break-glass abuse is repeated access to the records of celebrities, coworkers and family,
and repetition is a signal the arithmetic can act on. Five per twenty-four-hour epoch is
clinically generous and fatal to the snooping pattern, and unlike every deployed control it
is not a setting an administrator can be talked into disabling.</p>

<div class="refs">Example rate-limiting extension on the CMZ credential system, keyed-verification credential literature.</div>

<!--
Ask a clinician in the room how many genuine break-glass events they have had in one day.
The answer is almost always zero or one, which is what makes five invisible to legitimate
use.
-->

---

# Four properties, and P1 is the load-bearing one

<p><b>P1, normal-path privacy.</b> For <Kt f="bg\!=\!0"/>, the joint view of
any coalition of verifiers <i>and the entire audit committee</i> is computationally
independent of holder identity. This follows from Module 3 unchanged, because no ciphertext
exists to open. The committee gains nothing at all on ordinary traffic, and that separation
is the headline result.</p>

<p><b>P2, emergency attributability.</b> For <Kt f="bg\!=\!1"/>, any quorum
of <span class="k-mono">t</span> recovers <Kt f="m_{DID}"/>, and soundness
of <Kt f="\pi_{link}"/> guarantees it is the identifier the issuer signed
rather than a value the holder chose.</p>

| Property | Holds against | Follows from |
|---|---|---|
| P1 normal-path privacy | all verifiers and the entire audit committee | commitment hiding, Module 3 unchanged |
| P2 emergency attributability | a dishonest holder | soundness of the linking proof |
| P3 authority-free detection | any observer, no committee needed | Lagrange interpolation at k+1 shares |
| P4 opening non-transitivity | the audit committee itself | per-event encryption under a fresh r |



<!--
SPOKEN, not on the slide:
P3, authority-free abuse detection. Any observer of k+1 break-glass presentations from
 one holder in one epoch recovers sk_H without committee involvement. P4, opening non-
transitivity. Opening one break-glass event reveals nothing about that holder's other 
presentations, normal or emergency, below the threshold. This is the non-obvious prope
rty, and it is what separates the construction from deanonymising a person outright.

P1 is the claim a reviewer will test hardest, because it is the one that would be
catastrophic if false. State the mechanism: for bg = 0 there is literally no ciphertext,
so there is nothing for a committee to hold.
-->

---

# Where this is exposed, stated before a reviewer states it

| Exposure | Severity | Mitigation |
|---|---|---|
| verifiable encryption cost, unmeasured | blocks the claim until measured | measure Δ on the emergency path only |
| false provider lockout at the rate limit | harms patients | committee-issued top-up shares |
| epoch boundary timing leak | low | population size, as with the status list |
| verifier and committee collusion | intentional | those events must be attributable |
| one extra hidden attribute per schema | negligible | counted, not assumed away |

<p><b>Verifiable encryption is not free and has not been measured.</b> Camenisch-Shoup is
Paillier-based and heavy. The normal path adds zero, and only
<Kt f="bg\!=\!1"/> presentations pay Δ. If Δ turns out to be 400 ms that is
still acceptable for an emergency path, but it has to be reported rather than buried, and Δ
is the single number the evaluation section must produce.</p>

<p><b>The rate limit can lock out a clinician who needs it.</b> A mass-casualty event with
twelve genuine overrides deanonymises at the sixth. The failure mode is a false provider
lockout, and it is the one that harms patients. The escape hatch is committee-issued top-up
shares on a fresh polynomial, and that path has to exist and has to be faster than the
emergency it serves. A cryptographic control that can delay care during a bus crash is not
deployable whatever its security properties.</p>

<!--
SPOKEN, not on the slide:
Epoch boundaries leak coarse timing. An observer learns that somebody in the populatio
n invoked break-glass during epoch e. Population size mitigates this, which is the sam
e argument the status-list anonymity set already relies on. Verifier and committee col
lusion deanonymises the events they witnessed. This is intentional and should be state
d as intentional: those are precisely the events regulation says must be attributable.
 P1 guarantees normal traffic survives even that collusion. Each schema grows by one h
idden attribute, since sk_H must be signed in. Cheap, and it should be counted rather 
than assumed away.

Ending the module on weaknesses rather than on the contribution is what makes it a result
and not a pitch. The lockout objection is the one a clinician raises; concede it and show
the escape hatch rather than defending the parameter.
-->
