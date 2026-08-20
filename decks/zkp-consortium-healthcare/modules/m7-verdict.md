# Reference 23 is Shamir 1979, where reference 24 is meant

<p>Section V-F states: <i>"we adopt the approach of prior work [23]"</i> for
threshold-friendly BBS+ signing. Reference [23] is Shamir, <i>How to share a secret</i>,
CACM 22(11), 1979. That paper is secret sharing. It contains no signing protocol of any
kind, and certainly not a threshold protocol for a signature whose exponent is
<Kt f="1/(x+e)"/>.</p>

<p>The intended reference is [24], IACR ePrint 2023/602. Counting in-body citations across
all twenty-four references: <span class="hl">[24] never appears in the body at all</span>,
and neither does [18]. The right reference is in the list and the wrong one is in the text.</p>

| Reference | Cited in body | Should be |
|---|---|---|
| [23] Shamir, <i>How to share a secret</i>, CACM 1979 | 1 time, in Section V-F | not cited there |
| [24] <i>Threshold BBS+ Signatures</i>, ePrint 2023/602 | 0 times | cited in Section V-F |
| [18] W3C Verifiable Credentials Data Model v2.0 | 0 times | cited or removed |
| [21] Dock Labs blog post, for LegoGroth16 | 1 time, in Section V-H | Campanelli, Fiore, Querol, CCS 2019 |

<!--
SPOKEN, not on the slide:
This matters because of what the paragraph says immediately before it. The text correc
tly identifies that the signing exponent is not linear in the key, which is the hard p
art of the problem. A reviewer who follows the citation lands on a 1979 paper about po
lynomial interpolation and concludes the difficulty was raised and dropped.

Deliver this first because it is the cheapest to act on and the easiest for a reviewer to
find. Twenty seconds of editing removes the fastest available objection to the paper.
-->

---

# The notebook adds coordinates and calls it a curve

```python
class EcPt:
    def __add__(self, other):
        return EcPt(self.x + other.x, self.y + other.y)

class PairingGroup:
    def pair(self, pt1, pt2):
        return f"pairing({pt1}, {pt2})"
```

<div class="fig-row">
  <figure><img src="/figs/ec-add.png" alt=""/></figure>
  <div class="fig-note">
    <p>Point addition is a chord construction followed by a reflection. The code above adds
    x-coordinates and y-coordinates as plain integers. The pairing returns a formatted
    string.</p>
    <p><span class="k-mono">Bn.random()</span> returns
    <span class="k-mono">randint(1, 10**9)</span>, roughly thirty bits, against a stated
    modulus of <span class="k-mono">2**256 − 1</span>, which is neither prime nor a curve
    order. The label <span class="k-mono">"BLS12-381"</span> is a string on a class that
    never touches a curve.</p>
  </div>
</div>


<div class="refs">Costello, Fig. 2.5: what point addition actually is.</div>

<!--
SPOKEN, not on the slide:
Every millisecond in the notebook's plots is therefore the cost of Python integer ar
ithmetic and object allocation. None of it can appear in the paper, and if the venue
 runs artifact review the outcome is worse than a rejection. The experimental design
 is sound: test_scalability sweeps attribute counts while holding the revealed count
 fixed, which is exactly the right shape for the schema-independence claim. Keep the
 design and replace the apparatus. The IETF BBS draft ships test vectors, and a sing
le known-answer assertion against a real vector kills a mock immediately regardless 
of how complete its interface looks.

This slide is only readable because the audience has now seen the real addition figure.
That is why the critique comes last rather than first.
-->

---

# The circom prototype holds the only honest measurement in the repository

| Groth16 over Poseidon, 100 iterations, i5-1135G7 | Value |
|---|---|
| proof generation, mean | 89.4 ms |
| proof generation, p95 | 98.3 ms |
| verification, mean | 12.5 ms |
| end to end, mean | 103.4 ms |
| end to end, p95 | 113.1 ms |
| peak resident set | 369.9 MB |

<p>A reproducible circuit-based baseline, and the correct reference point for the linking circuit. The evaluation must produce one number: Δ, the cost of the <Kt f="bg\!=\!1"/> path.</p>

<p>The result the evaluation must produce is a single number. Normal presentations pay zero
and are byte-identical to Section V-D; only <Kt f="bg\!=\!1"/> presentations
pay Δ. Add a sweep over the rate limit and epoch length to identify the clinically usable
region, reusing the policy-surface script already written for
<Kt f="\varepsilon_{opt}(\alpha,\rho)"/>.</p>

<!--
Present Δ as a target, not an achievement. Naming the unmeasured quantity as unmeasured is
what separates a design from a claim.
-->

---

# Two contributions instead of five, and the trade stated as a trade

| Section | Recommendation | Reason |
|---|---|---|
| V-F threshold issuance | keep, fix the citation | the non-linearity observation is correct and the reference is wrong |
| V-G gateway delegation | keep, add the third device tier | BBS# makes the two-way split out of date for secure-element devices |
| V-H range predicates | compress to three sentences or move to future work | known composition pattern, blog-post citation, no property proved |
| new: accountable break-glass | promote to second load-bearing contribution | closes a Required HIPAA control the design structurally cannot meet |

<p>A paper carrying five one-paragraph extensions reads as a list, and reviewers say so. Two
contributions each carrying a construction, a security argument and a measurement read as a
paper. The break-glass section reuses the shared-commitment trick from V-H, so cutting that
subsection does not lose the idea, only the paragraph.</p>

<p>Confidence, stated explicitly: that the gap is real and specific to healthcare, high.
That nobody has published it, moderate to high pending the health-informatics search. That
adding this as a fourth one-paragraph subsection would be worse than not adding it at all,
high.</p>

<!--
ASK THE ROOM: Cost a ten-attribute verification, and name the control this design fails

ASK THE ROOM: 

End on the action rather than on a summary. The citation fix costs twenty seconds and is
the single highest-value edit available.
-->
