<div class="slidi t-title">
  <div class="slidi-box s-title z-title">
  <p>Selective disclosure credentials for consortium healthcare</p>
  </div>
  <div class="slidi-box s-byline z-lede">
  <p>Department of Computer Science, Abu Dhabi University</p>
  </div>
</div>

<!--
White, quiet. The thesis is spoken, never printed.
-->

---

<div class="slidi t-section-open">
  <div class="slidi-box s-header"><div class="slidi-header">A pairing is expensive, and that decides the primitive</div></div>
  <div class="slidi-box s-lede z-lede">
  <p>Everything after this is a consequence of one measurement.</p>
  </div>
</div>

<!--
Do not read the header. State the measurement and let them read it.
-->

---

<div class="slidi t-figure-full">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/ec-add.png" alt=""/>
  </div>
  <div class="slidi-box s-line z-note">
  <p>The chord rule turns a set of points into a group. Nothing else about the geometry is used again.</p>
  </div>
  <div class="slidi-refs">Costello, Pairings for Beginners, Fig. 2.5</div>
</div>

<!--
Say: assumption, heavily attacked since 1985. Not a theorem.
-->

---

<div class="slidi t-figure-full-note">
  <div class="slidi-box s-figure a-center">
  <img src="/figs/schnorr.png" alt=""/>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Three moves. The commitment is fixed before the challenge exists, and the response carries the witness masked by fresh randomness.</p>
  <p>Reusing that randomness gives a verifier two equations in two unknowns, which solve.</p>
  </div>
  <div class="slidi-refs">Boneh and Shoup, Fig. 19.1: Schnorr identification</div>
</div>

<!--
This is how signing keys were extracted from production ECDSA.
-->

---

<div class="slidi t-table-lede">
  <div class="slidi-box s-lede">
  <p>One pairing is roughly seventy-seven thousand field multiplications, and about nine G1 scalar multiplications.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>BBS+ verification, ten attributes</th>
      <th>Count</th>
      <th>Cost</th>
    </tr></thead>
    <tbody>
      <tr><td>pairings</td><td>2</td><td>5.276 ms</td></tr>
      <tr><td>G1 scalar multiplications</td><td>10</td><td>2.979 ms</td></tr>
      <tr><td>G1 additions</td><td>~11</td><td>0.013 ms</td></tr>
      <tr><td>total</td><td></td><td>8.27 ms</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Two thirds of the cost is two operations, and the pairing term is constant in the schema size.</p>
  </div>
  <div class="slidi-refs">Doerner et al., IACR ePrint 2023/602, Table 1</div>
</div>

<!--
Stay silent while they read the table. Then one sentence.
-->

---

<div class="slidi t-application">
  <div class="slidi-box s-scenario">
  <p>A ward gateway serves forty infusion pumps and polls each one every thirty seconds.</p>
  </div>
  <div class="slidi-box s-table">
  <table>
    <thead><tr>
      <th>Quantity</th>
      <th>Value</th>
    </tr></thead>
    <tbody>
      <tr><td>verifications per hour</td><td>4,800</td></tr>
      <tr><td>at 8.27 ms each</td><td>11 s of CPU per hour</td></tr>
      <tr><td>at 400 ms each</td><td>32 min per hour, impossible</td></tr>
    </tbody>
  </table>
  </div>
  <div class="slidi-box s-consequence z-note">
  <p>The cost model decides whether the controller already in the ward is sufficient, or whether the design needs a gateway.</p>
  </div>
</div>

<!--
This is the slide a deployer remembers.
-->

---

<div class="slidi t-equation-hero">
  <div class="slidi-box s-equation a-center">
  <Kt block f="e\big(A,\ X\cdot g_2^{\,e}\big) \;=\; e\big(B,\ g_2\big)"/>
  </div>
  <div class="slidi-box s-callouts">
  <div class="ann">
    <div><b><Kt f="A"/></b> the signature element, one G1 point, 48 bytes</div>
    <div><b><Kt f="X = g_2^{x}"/></b> the issuer public key, from the ledger</div>
    <div><b><Kt f="e"/></b> a fresh per-signature scalar</div>
    <div><b><Kt f="B"/></b> the commitment to every attribute</div>
  </div>
  </div>
  <div class="slidi-box s-note z-note">
  <p>Note the shape of the exponent <Kt f="1/(x+e)"/>; it is what obstructs threshold issuance.</p>
  </div>
</div>

<!--
Point at X while saying the issuer key is here.
-->
