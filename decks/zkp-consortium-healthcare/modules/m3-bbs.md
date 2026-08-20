# The scheme, as the literature writes it

<div class="fig-row">
  <figure><img src="/figs/bbs-scheme.png" alt=""/></figure>
  <div class="fig-note">
    <p><b>KeyGen.</b> <span class="k-mono">x ← Zp</span>, publish
    <span class="k-mono">X = g₂^x</span>. One key pair signs every credential this issuer
    will ever issue, for every entity class, under every schema.</p>
    <p><b>Sign.</b> Sample <span class="k-mono">e, s</span>; form
    <Kt f="B = g_1 h_0^{s}\prod_i h_i^{m_i}"/>; output
    <Kt f="A = B^{1/(x+e)}"/> and <span class="k-mono">σ = (A,e,s)</span>.</p>
    <p><b>Verify.</b> <Kt f="e(A, X g_2^{e}) = e(B, g_2)"/>.</p>
  </div>
</div>

$$e\big(A,\ X\cdot g_2^{\,e}\big) \;=\; e\big(B,\ g_2\big)$$

<div class="ann">
  <div><b>A</b> the signature element, one G₁ point, 48 bytes</div>
  <div><b>X = g₂ˣ</b> the issuer public key, from the ledger</div>
  <div><b>e</b> a fresh per-signature scalar</div>
  <div><b>B</b> the commitment to every attribute</div>
</div>


<div class="refs">Tessaro &amp; Zhu, <i>Revisiting BBS Signatures</i>, EUROCRYPT 2023, Fig. 3.</div>

<!--
SPOKEN, not on the slide:
Using the published notation rather than my own is deliberate: the audience will rea
d Tessaro and Zhu, the IETF draft and the W3C cryptosuite next, and a divergent set 
of symbols costs a translation step at every one of them. The verification identity 
follows from bilinearity in three steps: A^(x+e) = B, therefore e(A, g₂^(x+e)) = e(B
, g₂), therefore e(A, g₂^x·g₂^e) = e(A, X·g₂^e). Note the shape of the exponent ; it
 becomes the obstacle to threshold issuance.

Point at X on the left while saying "the issuer key is here". The spoken word and the
visual reference must land together, and this is the identity the audience is asked to
read back later.
-->

---

# A new schema costs a hashed string

$$h_k \;=\; \mathrm{HashToG_1}\big(\texttt{schema-id} \,\Vert\, k\big), \qquad k = 0,\dots,L$$

| Step required to add a credential schema | zk-SNARK circuit | BBS+ |
|---|---|---|
| author the arithmetic circuit | required | not applicable |
| run a trusted setup ceremony | required in most constructions | none |
| distribute a proving key | required | none |
| redeploy verifiers | required | none |
| agree a schema identifier string | not applicable | the whole procedure |

<p>Message generators are derived deterministically and offline by every consortium member
from a public string. Nothing secret is created, so nothing has to be destroyed afterwards
and there is no ceremony transcript for a later participant to distrust. A hospital adding
a device certificate format in 2027 generates no key, runs no ceremony, and redeploys no
verifier.</p>



<!--
The concession is the credible part of the argument. A comparison that finds no advantage
on the other side is not a comparison.
-->

---

# Presentation randomises the signature and blinds the hidden attributes

<div class="fig-row">
  <figure><img src="/figs/cred-present.png" alt=""/></figure>
  <div class="fig-note">
    <p>The holder never sends <span class="k-mono">σ</span>. It computes
    <Kt f="A\' = A^{r}"/> for fresh <span class="k-mono">r</span>, blinds
    <span class="k-mono">e</span>, <span class="k-mono">s</span> and every hidden
    <span class="k-mono">mᵢ</span>, and runs the Sigma protocol of Fig. 19.5 over the
    result.</p>
    <p>The verification relation survives rescaling because the check is a relation, not a
    value, so <span class="k-mono">r</span> cancels on both sides.</p>
  </div>
</div>

<p>Presenting <span class="k-mono">A</span> directly would make it a permanent correlation
handle: two verifiers comparing logs a year apart would see the same group element and link
the visits without cooperating in real time. Randomisation makes each presentation
uniformly distributed and independent of every other. Reusing <span class="k-mono">r</span>
destroys exactly this property and nothing else, unforgeability survives, and only
unlinkability fails, which is the separation the next slide is about.</p>

$$\text{PK}\Big\{(e,s,\{m_i\}_{i\in\bar{D}}) \ :\ e(A',\,X g_2^{\,e}) = e\big(g_1 h_0^{\,s}\textstyle\prod_{i\in D}h_i^{m_i}\prod_{i\in\bar{D}}h_i^{m_i},\,g_2\big)\Big\}$$

<div class="refs">Credential presentation, keyed-verification credential literature.</div>

<!--
The disclosed set D is chosen at presentation time, not fixed at issuance. One credential
serves a hospital asking for specialty and status, a pharmacy asking only for status, and
an audit asking for issuer and expiry.
-->

---

# Unforgeability and hiding rest on different assumptions and need separate proofs

<div class="fig-row">
  <div class="fig-note" style="max-width:48%">
    <p><b>Unforgeability ← q-SDH.</b> Given
    <span class="k-mono">(g, g^x, g^x², ..., g^x^q)</span>, output
    <span class="k-mono">(c, g^(1/(x+c)))</span> for any <span class="k-mono">c</span> you
    choose. Note that this output <i>is</i> a BBS+ signature with <span class="k-mono">c</span>
    in place of <span class="k-mono">e</span>.</p>
    <p>The reduction answers signing queries by fixing the <span class="k-mono">e</span>
    values in advance, which makes the simulation perfect because the adversary never
    chooses them. A forgery on a fresh <span class="k-mono">e</span> yields a q-SDH solution
    directly.</p>
  </div>
  <div class="fig-note">
    <p><b>Hiding ← the commitment, and Sigma zero knowledge.</b> Three separate arguments,
    none of which mentions q-SDH: the randomised <span class="k-mono">A'</span> is uniform
    in G₁; the blinded exponents are uniform in Zp; the Sigma protocol has a simulator.</p>
    <p>q-SDH is strictly stronger than discrete logarithm: it hands the adversary a whole
    polynomial family of hints and still assumes hardness. A room that accepts DL without
    blinking should be told this is a larger ask.</p>
  </div>
</div>

$$\text{q-SDH:}\quad \text{given } (g,\,g^{x},\,g^{x^{2}},\dots,g^{x^{q}}) \ \text{ output } \Big(c,\ g^{\frac{1}{x+c}}\Big)$$

<p>Neither property implies the other, and applied work routinely gestures at one hardness
assumption as though it delivered both. A scheme can be perfectly unforgeable and leak
every hidden attribute; a scheme can hide perfectly and be trivially forgeable. The source
paper states this separation correctly in Section V-E, which is the strongest paragraph in
it, and the same discipline is applied to the contribution in the final module.</p>

<!--
This is the paragraph a knowledgeable reviewer will look for. If it is present they read
the rest more generously, and if it is absent they assume the author has not thought about
which assumption buys what.
-->

---

# BBS+ is constant-size and needs no setup

<div class="fig-row">
  <figure><img src="/figs/ac-comparison.png" alt=""/></figure>
  <div class="fig-note">
    <p>CL signatures are RSA-based, well established, and carry a 2048-bit modulus that
    makes both credentials and proofs substantially larger.</p>
    <p>PS signatures are pairing-based and competitive; the practical difference is
    standardisation momentum rather than asymptotics.</p>
    <p>Keyed-verification schemes are faster still and assume the issuer and verifier share
    a key, which a consortium of mutually independent members cannot assume.</p>
  </div>
</div>

<div class="fig-row">
  <figure><img src="/figs/kvac-sizes.png" alt=""/></figure>
  <div class="fig-note">
    <p>Presentation size grows with the number of <i>hidden</i> attributes, since each adds
    one scalar response; disclosed attributes add nothing to the proof.</p>
    <p>Revealing more therefore makes the presentation smaller, so bandwidth and privacy
    trade against each other directly rather than aligning.</p>
  </div>
</div>

<div class="refs"><sup>1</sup>Attribute-based multi-show unlinkable anonymous credential schemes; n denotes the attribute count. &nbsp;·&nbsp; <sup>2</sup>Concrete communication and space costs for keyed-verification credential systems.</div>

<!--
ASK THE ROOM: Which property fails if the presentation randomness is reused?  Unforgeability, zero knowledge, or both? Name which, and name the mechanism.

ASK THE ROOM: 

The keyed-verification row is the honest counterargument: if issuer and verifier are the
same organisation, this design is more machinery than the problem requires. The consortium
assumption is what rules it out, and that assumption should be defended when challenged.
-->
