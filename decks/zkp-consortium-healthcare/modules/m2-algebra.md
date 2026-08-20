# The chord rule turns a set of points into a group

<div class="fig-row">
  <figure><img src="/figs/ec-add.png" alt=""/></figure>
  <div class="fig-note">
    <p>The line through P and Q meets the curve at exactly one third point. Reflect it
    across the x-axis and call the result P + Q.</p>
    <p>Closure, associativity, identity and inverses all hold, so the point set under this
    rule is a group. Nothing else about the geometry is needed.</p>
    <p><Kt block f="\lambda=\frac{y_2-y_1}{x_2-x_1},\quad x_3=\lambda^2-x_1-x_2,\quad y_3=\lambda(x_1-x_3)-y_1"/></p>
  </div>
</div>

<p>Forward is cheap and backward is not. Computing <Kt f="kP"/> from
<span class="k-mono">k</span> costs about <Kt f="\log k"/> doublings by
square-and-multiply; recovering <span class="k-mono">k</span> from
<span class="k-mono">P</span> and <Kt f="kP"/> has no known algorithm
faster than roughly <Kt f="\sqrt{q}"/> operations. That asymmetry is the
elliptic curve discrete logarithm problem, and it is an assumption that has been heavily
attacked since 1985 rather than a theorem.</p>

<div class="refs">Costello, <i>Pairings for Beginners</i>, Fig. 2.5: elliptic curve addition.</div>

<!--
The formulas sit beside the picture deliberately. Students who see only the geometry
cannot implement, and students who see only the formulas cannot debug.
-->

---

# Doubling uses the tangent, and doubling is what actually runs

<div class="fig-row stack">
  <figure><img src="/figs/ec-double.png" alt=""/></figure>
  <div class="fig-note">
    <p>With no second point, the tangent at P plays the role of the chord:</p>
    <p><Kt block f="\lambda=\frac{3x_1^{2}+a}{2y_1}"/></p>
    <p>Scalar multiplication is a doubling chain, so this is the operation a wallet
    executes thousands of times and the one whose cost appears in every table later in
    this talk.</p>
  </div>
</div>

<div class="fig-row stack">
  <figure><img src="/figs/ec-f11.png" alt=""/></figure>
  <div class="fig-note">
    <p>A deployed curve runs over a finite field, where the smooth picture disappears
    entirely and the points scatter across a grid. The chord rule survives the change;
    the geometry does not.</p>
    <p>Any figure of a smooth curve is a teaching aid for the algebra, never a depiction of
    what the implementation manipulates.</p>
  </div>
</div>

<div class="refs"><sup>1</sup>Costello, Fig. 2.6: elliptic curve doubling. &nbsp;·&nbsp; <sup>2</sup>Costello, Fig. 2.9: the points, excluding O, on E over F₁₁.</div>

<!--
The F₁₁ figure is the one that stops the smooth-curve picture being taken literally, which
is a misconception that survives whole courses.
-->

---

# G₁ and G₂ are distinct subgroups of the r-torsion, not arbitrary labels

<div class="fig-full"><img src="/figs/torsion.png" alt=""/></div>

<div class="fig-note-under">
    <p>The r-torsion has a two-dimensional structure. The pairing is defined between two
    distinct order-r subgroups because it is degenerate within either one alone, and that
    is the reason two groups appear rather than one.</p>
    <p><Kt block f="e:\ \mathbb{G}_1\times\mathbb{G}_2\rightarrow\mathbb{G}_T"/></p>
  </div>

<p>The only property that gets used downstream is bilinearity, and it is worth stating in
all three forms because a verifier exploits the equivalence between them:</p>

$$e(aP,\,bQ)=e(P,\,Q)^{ab}=e(abP,\,Q)=e(P,\,abQ)$$

<p>Two secret scalars hidden inside two curve points reappear as a single exponent on one
field element. A verifier can therefore test a relation between products of unknown
scalars without learning any of them, and every signature verification in this talk is an
instance of that test.</p>

<div class="refs">Costello, Fig. 5.3: the r-torsion, each point in a distinct coset.</div>

<!--
This slide is the hinge of the module. If the room takes one identity away, it is the
bilinearity line, because the BBS+ verification equation is nothing but that identity
applied twice.
-->

---

# Dropping the isomorphism keeps the signature small

<div class="fig-row">
  <figure><img src="/figs/pair-t3.png" alt=""/></figure>
  <div class="fig-note">
    <p>No efficiently computable isomorphism runs between G₁ and G₂ in either direction.
    Removing it is a design choice, not a deficiency.</p>
    <p>It buys a cleaner hardness assumption and, more importantly here, it lets G₁ elements
    stay small: 48 bytes compressed against 96 for G₂ on BLS12-381.</p>
    <p>BBS+ puts the signature element <span class="k-mono">A</span> in G₁ for exactly that
    reason, which is why a credential is 112 bytes regardless of attribute count.</p>
  </div>
</div>

<div class="fig-row">
  <figure><img src="/figs/ietf-curves.png" alt=""/></figure>
  <div class="fig-note">
    <p>Real parameters for the curves in deployment, including the group order bit lengths
    that produce the byte counts quoted above and throughout the rest of this talk.</p>
  </div>
</div>

<div class="refs"><sup>1</sup>Costello, Fig. 4.9: type-3 pairings. &nbsp;·&nbsp; <sup>2</sup>Costello, Table 6.1: IETF-recommended pairing curve specifications.</div>

<!--
Do not assert 48 bytes without the parameter table. The number is used in the credential
size claim and in the device tiering argument, and both inherit its provenance.
-->

---

# A pairing costs 2.638 ms; a field multiplication costs 34 nanoseconds

<div class="fig-full tight"><img src="/figs/bls12381-ops.png" alt=""/></div>

<div class="fig-note-under">
    <p><Kt block f="\frac{2.638\times10^{-3}}{34.311\times10^{-9}} = 76{,}884"/></p>
    <p>One pairing is roughly <span class="hl">seventy-seven thousand</span> field multiplications, and about nine
    G₁ scalar multiplications.</p>
    <p>The consequence is a cost model with one rule: <b>count pairings first, then count
    scalar multiplications, and ignore everything else.</b></p>
  </div>

| BBS+ verification, ten attributes | Operation count | Cost |
|---|---|---|
| pairings | 2 | 5.276 ms |
| G₁ scalar multiplications | 10 | 2.979 ms |
| G₁ additions | ~11 | 0.013 ms |
| **total** | | **≈ 8.27 ms** |


<div class="refs">Doerner, Kondi, Lee, shelat, Tyner, <i>Threshold BBS+ Signatures</i>, IACR ePrint 2023/602, Table 1. BLS12-381, 255-bit group order.</div>

<!--
SPOKEN, not on the slide:
Two thirds of the cost is two operations, and the pairing term is constant in the sc
hema size. A forty-attribute schema costs 5.276 ms plus 11.914 ms, about 17.2 ms, be
cause only the linear term moved. This is the whole reason schema growth is affordab
le here and ruinous under a circuit construction.

ASK THE ROOM: Cost a forty-attribute verification from the table

ASK THE ROOM: 

The forty-attribute extrapolation is the checkpoint answer; do the ten-attribute one on the
slide and leave the extrapolation for the room.
-->
