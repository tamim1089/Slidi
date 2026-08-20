# One issuer key means one administrator can mint anything

<div class="fig-row">
  <figure><img src="/figs/threshold-setting.png" alt=""/></figure>
  <div class="fig-note">
    <p>Whoever holds <span class="k-mono">x</span> issues credentials unilaterally, and
    every forgery verifies perfectly under Eq. 6 because it was signed correctly. The
    cryptography does not break; the custody model does.</p>
    <p>Replace the single key with a <Kt f="t"/>-of-<Kt f="n"/>
    committee: a department head, a compliance officer, a medical-board representative.</p>
  </div>
</div>

<p>Shamir secret sharing distributes a degree-<span class="k-mono">(t−1)</span> polynomial
whose constant term is the key. Any <span class="k-mono">t</span> shares determine it;
any <span class="k-mono">t−1</span> leave every value equally likely, and that guarantee is
information-theoretic rather than computational. Distributed key generation establishes the
polynomial without anyone ever holding <span class="k-mono">x</span>: the public key exists
and the private key never materialises on any machine at any moment.</p>

<p>The obstacle is that a BBS+ signature is not linear in the key. Lagrange recombination
gives <Kt f="x = \sum_j \lambda_j x_j"/>, but the signing exponent is
<Kt f="1/(x+e)"/>, and <span class="hl">reciprocals of a sum are not the sum of
reciprocals</span>. Summing shares to recover <span class="k-mono">x</span> and then signing
defeats the entire purpose; multiplying partial signatures produces a value that verifies
against nothing. A dedicated multiparty signing protocol is required, and this is why
threshold BBS+ is its own paper rather than an exercise.</p>

<div class="refs">Doerner et al., IACR ePrint 2023/602, Fig. 1: a client requesting a signature from a group of signers.</div>

<!--
The source paper cites Shamir 1979 at this point, which is the wrong reference. It is the
subject of the final module; mention it here only if the authors are in the room.
-->

---

# Threshold issuance costs milliseconds and changes nothing downstream

<div class="fig-full"><img src="/figs/threshold-runtime.png" alt=""/></div>

<div class="fig-note-under">
    <p>One request from the client, two rounds among signers, and a response. The measured
    overhead against a single signer is the price of removing the single point of trust.</p>
    <p>Issuance happens once per credential, so this cost amortises across every subsequent
    presentation. That is the argument for paying it, and it is the same asymmetry from
    Module 0.</p>
  </div>


<div class="refs">Doerner et al., ePrint 2023/602, Fig. 3: total online protocol runtime against plain non-threshold signing.</div>

<!--
SPOKEN, not on the slide:
The output verifies under the unchanged public key using the ordinary verification e
quation. A verifier cannot distinguish a committee-issued credential from a single-s
igner one, and it does not need to: it was never checking who signed, only that the 
signature is consistent with X. No verifier changes, no ledger schema changes, no ho
lder changes. An institution can move to a committee on a Tuesday and nothing downst
ream notices.

SPOKEN, not on the slide:
Any coalition of t−1 members, however coordinated, cannot produce a valid signature 
or recover the key. The threshold structure is invisible past the issuer boundary. Verifiers, wallets and the ledger schema are unchanged, so nothing downstream has to be touched to deploy it.

"Invisible past the issuer boundary" is the deployability claim and the reason this
extension is worth keeping while the range-predicate one is not.
-->

---

# Some devices cannot compute a pairing, and delegation is the published answer

<div class="fig-row">
  <figure><img src="/figs/server-aided.png" alt=""/></figure>
  <div class="fig-note">
    <p>An implantable monitor has a usable RAM budget in the single-digit kilobytes; a
    BLS12-381 pairing working set is hundreds. This is not slower, it does not fit, and no
    amount of waiting helps.</p>
    <p>The server-aided setting is the published formalism for exactly this delegation, and
    it comes with a security model rather than an assertion.</p>
  </div>
</div>

<p>The device authenticates to its gateway with a symmetric MAC keyed at manufacture, which
every microcontroller carrying a SHA-256 block can compute. The gateway holds a delegation
credential from the manufacturer and proves on the device's behalf. The verifier checks both
links or rejects: the delegation against the manufacturer's ledger key, and the device's
attributes against the gateway's key. A compromised gateway therefore forges only inside its
own scope, because the first conjunct still binds to <Kt f="pk_{mfr}"/>.</p>

<div class="refs">Chairattana-Apirom, Harding, Lysyanskaya, Tessaro, <i>Server-Aided Anonymous Credentials</i>, IACR ePrint 2025/513, Fig. 1.</div>

<!--
A verifier that checked only the second link would accept any gateway claiming authority.
That is the obvious implementation bug in this design and worth naming aloud.
-->

---

# The wallet spends 1.31 ms; the secure element spends 69

<div class="fig-full tight"><img src="/figs/bbs-sharp-timings.png" alt=""/></div>

<div class="fig-note-under">
    <p>BBS# is a pairing-free variant retaining q-SDH unforgeability and multi-show
    unlinkability, running on plain secp256r1 with ECDSA or EC-Schnorr, algorithms
    certified secure elements already support.</p>
    <p>Read two rows. <i>Total generation time</i> is 1.76 / 1.31 / 2.37 ms.
    <i>NONEwithECDSA signature generation in the SE</i> is <span class="hl">11.3 / 69 / 11.4 ms</span>.</p>
  </div>


| Tier | Hardware | Mechanism |
|---|---|---|
| T1 | phone or tablet wallet | BBS+ directly; pairings affordable |
| T2 | secure element without pairing support: smartcard-class badges, TEE-backed devices | BBS#, roughly 70 ms end to end |
| T3 | implantable or disposable sensor, no asymmetric capability | gateway delegation |


<div class="refs">Desmoulins, Dumanois, Kane, Traoré, <i>Making BBS Anonymous Credentials eIDAS 2.0 Compliant</i>, IACR ePrint 2025/619, Table 1. Samsung A52S, Samsung S24 Ultra, iPhone X.</div>

<!--
SPOKEN, not on the slide:
The most secure hardware is the slowest component by a factor of fifty-three, and th
e anonymous-credential mathematics is nearly free beside it. Anyone budgeting a depl
oyment on cryptographic cost alone will be wrong by an order of magnitude, and the d
ominant term is key custody rather than any cryptographic property.

SPOKEN, not on the slide:
The source paper splits devices two ways and sends every constrained device to a gat
eway. BBS# exists because eIDAS 2.0 mandates unlinkability while EU-certified hardwa
re does not support pairing-friendly curves, and its existence makes the two-way spl
it out of date. The three-tier version confines delegation to the tier where nothing
 else works, which is a stronger claim than the one currently made.

This is a correction to the source paper rather than a summary of it, and should be
presented that way. The premise was true when written and is now contestable for T2.
-->

---

# Range predicates need a second proof system

<div class="fig-row pair">
  <figure><img src="/figs/range-timings.png" alt=""/></figure>
  <div class="fig-note">
    <p>Reveal-or-hide cannot express "firmware at least v2.3". Disclosing the exact build
    gives a verifier a fingerprint and a vulnerability lookup; hiding it makes the policy
    unenforceable.</p>
    <p>Composing the disclosure proof with a small range circuit over a shared Pedersen
    commitment resolves it, following the LegoSNARK composition pattern.</p>
  </div>
</div>

<p>The circuit encodes one comparison and is therefore fixed in size regardless of whether
the schema carries six attributes or sixty. It does not reintroduce the per-schema circuit
cost that motivated choosing BBS+ in the first place, and only the predicates a verifier
actually requests are paid for. Plain reveal-or-hide attributes remain circuit-free.</p>

<p>The exact fingerprinting objection is what makes this more than a convenience. A precise
firmware string plus a model number narrows a device population sharply, and against a
managed fleet it approaches an identifier. That is the argument for the extension; the
argument against keeping it in the paper is that the composition is a known pattern, the
current citation is a vendor blog post rather than Campanelli, Fiore and Querol, and no
property is proved about it.</p>

<div class="refs">Bünz et al., <i>Bulletproofs</i>, IACR ePrint 2017/1066: timings for range proofs and for arithmetic circuits.</div>

<!--
ASK THE ROOM: A ward badge has a smartcard secure element and no pairing support. Which tier?  Name the tier, and name what the alternative would cost it.

ASK THE ROOM: 

State the trade with a position: this subsection should be compressed to three sentences to
make room for the contribution, and the idea survives because break-glass reuses its
shared-commitment trick.
-->
