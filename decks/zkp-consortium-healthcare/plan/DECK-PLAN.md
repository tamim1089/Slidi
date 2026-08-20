# Deck plan: Selective disclosure credentials for consortium healthcare

Planning document. Written before slide one, per the cognitive-slides workflow.
Nothing gets built until every slide below has a claim, a figure, and a reason to exist.

---

## 1. The frame

Three questions, answered explicitly, because everything downstream depends on them.

**Projected or read alone?** Projected, with real presenter notes carrying the elaboration.
Body floor 24, header floor 36. Slidev's default canvas is 980x552 px against PowerPoint
widescreen at 960x540 pt, so one Slidev pixel is one point to within 2%. The 24pt rule
therefore becomes a literal 24px rule, and it will feel aggressive. That is the point: it
caps a slide at roughly four short lines and forces the material to spread out, which is
where the slide count comes from.

**Novice or practitioner?** Split, and the split is deliberate. On the cryptography the
audience is assumed to know nothing: groups, discrete logarithm, elliptic curves, pairings
and zero knowledge all get built from zero with worked traces. On the systems and
regulatory material the audience is assumed competent, so those sections drop the
scaffolding and move at pace. This follows the expertise-reversal caveat in
`cognitive-basis.md`: scaffolding that helps a novice on pairings actively costs a
practitioner on architecture.

**Exit test.** Fifteen things the learner does unaided. Every slide serves one of these or
it is cut. This list was written before the spine and did not change afterwards.

| # | The learner can... |
|---|---|
| X1 | Explain why a healthcare consortium cannot run one central identity provider, in terms of who owns which entity |
| X2 | State the three ZKP properties, and name the one that q-SDH does **not** buy you |
| X3 | Given `sigma` over 7 attributes and `D = {3,5}`, say exactly what the verifier learns |
| X4 | Explain why presenting `A` directly breaks unlinkability, and what randomising it fixes |
| X5 | Read `e(A, X g2^e) = e(g1 prod hi^mi, g2)` and say which side carries the issuer key |
| X6 | Estimate a 10-attribute BBS+ verification from the BLS12-381 cost table, in ms |
| X7 | Say why a new schema costs a circuit under zk-SNARKs and a string under BBS+ |
| X8 | Choose accumulator vs status list for a stated consortium size and defend it |
| X9 | Explain why `1/(x+e)` blocks naive Lagrange recombination of partial signatures |
| X10 | Given a device that cannot compute a pairing, place it in T1/T2/T3 and justify |
| X11 | Name the HIPAA Required control that plain selective disclosure cannot satisfy |
| X12 | Draw a break-glass presentation: the three objects, and what each one proves |
| X13 | Explain why k+1 shares of a degree-k polynomial reveal the secret and k shares do not |
| X14 | Say what P1 guarantees that P2 does not, and why they need separate proofs |
| X15 | Name the three defects in the current paper, ranked by how fast a reviewer finds them |

---

## 2. Visual language

Palette lifted verbatim from `assets/deck_kit.js` so this deck and any PPTX built from the
same skill are visually identical. Semantic, not decorative.

| Token | Hex | Means |
|---|---|---|
| `paper` | `#FFFFFF` | canvas |
| `ink` | `#1B1B1E` | body text, structural strokes |
| `deep` | `#2B2D42` | dark-slide field, diagram bodies |
| `mute` | `#8D99AE` | strokes only, never text |
| `muteText` | `#4A5666` | captions, secondary reading |
| `wash` | `#EDF2F4` | panel fill |
| `accent` | `#A81A1A` | the one critical path. On security slides: compromised |
| `accentWash` | `#FBE3E3` | 8% tint, capped at 12% |
| `code` | `#24527E` | code keywords only, deliberately not the accent |
| `verify` | `#3A5E4E` | a proof that closed, a handshake that authenticated |
| `night` | `#121212` | divider and recovery slides |

Two families: one sans for prose, one mono for every identifier, literal and variable.
Colour bindings hold deck-wide (ERGO-25): the holder's secret `sk_H` is accent wherever it
appears, from slide 60 to slide 150. Hidden attributes are `mute`; disclosed attributes are
`ink`; anything verified is `verify`.

Hard constraints carried into the CSS so they cannot be violated by accident: no rule under
any title, no gradients, no shadows, no transitions, no accent stripes, no legend boxes, no
justified text, index without total, 8px grid.

---

## 3. Figure policy

231 figures were extracted from 24 downloaded papers with `pdf_figure_extractor.py`. Most
are security-game definitions and are useless as teaching objects. The policy:

- **Draw the mechanism myself** as inline SVG for every conceptual figure. A pairing, a
  Sigma protocol, a byte column, a delegation chain and a Shamir polynomial are all things
  the learner must see constructed, not photographed.
- **Use an extracted figure only where it carries measured evidence** I cannot generate:
  benchmark tables and timing plots from the literature. These get a citation in the lower
  margin at 14px (GRID-69).
- Maths is real KaTeX, rendered by Slidev natively, never Unicode approximation (MATH-01).

Extracted figures actually used, and why:

| File | Source | Carries |
|---|---|---|
| `tbl-001-runtime-of-basic-arithmetic-operations...` | Threshold BBS+ 2023/602 | The whole cost argument: pairing 2.638 ms vs field multiply 34.311 ns |
| `tbl-001-timings-in-milliseconds-ms-of-the-whole-bbs...` | BBS# 2025/619 | Per-device wallet timings, secure-element cost split |
| `fig-003-the-total-runtime-of-our-online-protocol...` | Threshold BBS+ | Threshold issuance overhead against plain signing |
| `fig-002-computation-time-for-revocation-artifact...` | UPPR 2025/1919 | Revocation artifact generation cost |
| `fig-003-gas-cost-for-updating-the-revocation-artifact` | UPPR | On-chain revocation cost in currency |
| `fig-001-generation-of-a-three-layer-bloom-filter...` | UPPR | Bloom filter cascade, the accumulator alternative |
| `fig-006-on-the-left-we-plot-...-prover-running-time` | STARK | Prover cost scaling, the thing BBS+ avoids |
| `tbl-001-comparison-of-related-proposals...` | Health-zkIDM | Prior healthcare ZKP systems |
| `fig-002-high-level-overview-of-our-approach` | Traceable AC 2025/126 | Nearest prior work on tracing |
| `fig-002-ideal-functionality-fp-c-for-papr-credentials` | PAPR 2023/137 | Nearest prior work on auditable revocation |
| `tbl-002-range-proofs-performance-and-proof-size` | Bulletproofs | Range predicate cost |
| `fig-004-proof-sizes-proof-generation-times...` | Server-aided AC | Delegation cost, the gateway analogue |

Everything else in `figs/` stays unused. An unused extraction is not waste; picking twelve
from 231 is the selection doing its job.

---

## 4. Module structure

Eight modules, each a separate `.md` file imported by `slides.md` via `src:`. This matches
the skill's instruction to build 50+ slide decks in modules sharing one palette, and keeps
any single file editable.

| Module | Slides | Serves |
|---|---|---|
| M0 Problem | 1–14 | X1 |
| M1 Zero knowledge | 15–36 | X2 |
| M2 Algebra | 37–58 | X5, X6 |
| M3 BBS+ | 59–84 | X3, X4, X5, X7 |
| M4 System | 85–102 | X1, X8 |
| M5 Extensions | 103–122 | X9, X10 |
| M6 Break-glass | 123–150 | X11, X12, X13, X14 |
| M7 Verdict | 151–158 | X15 |

Checkpoints every 5 to 7 content slides, always after a hard idea. Dark dividers at module
boundaries. Blank recovery slides after the three hardest passages: the simulator, the
pairing equation, and the Shamir threshold.

---

## 5. The claim spine

Every headline is a falsifiable claim. Topic phrases are rejected on sight. `[D]` marks a
dark divider, `[C]` a checkpoint, `[B]` a blank recovery slide, `[F]` an extracted figure
with citation.

### M0 · The problem (1–14)

| # | Headline (claim) | Evidence |
|---|---|---|
| 1 | No hospital owns the doctor it is checking | Four entity classes, ownership arrows crossing three institution boxes |
| 2 | A cardiologist is credentialed once and works in five places | One clinician node, five hospital boxes, one issuing edge marked accent |
| 3 | Centralising identity puts every record behind one key | Star topology, hub marked accent, blast radius shaded |
| 4 | The consortium sits between one trust root and none | Three topologies side by side: central, consortium, open |
| 5 | Today the second hospital phones the first | Sequence diagram, synchronous query marked accent as the failure |
| 6 | That call leaks who is asking about whom | Same diagram, the leaked tuple boxed |
| 7 | Regulation asks for the minimum, not the record | Attribute vector, one field lit, the rest dimmed |
| 8 | Fraud runs on identity, not on encryption | Measured: 324 defendants, $14.6bn intended loss, June 2025 takedown |
| 9 | 800 AI-generated doctor pages reached $401m | The single case, one number, no chart |
| 10 | Entity authenticity is the underserved half | 2x2: patient privacy vs entity authenticity, literature plotted |
| 11 | [F] Healthcare ZKP work targets patients, not providers | Health-zkIDM comparison table |
| 12 | [C] Which of these four entities can a hospital verify alone? | Question, answer absent |
| 13 | You will be able to do these fifteen things | The exit-test list, the session's measurable target (PACE-03) |
| 14 | [D] First: what a proof of knowledge actually is | Dark divider |

### M1 · Zero knowledge from nothing (15–36)

| # | Headline (claim) | Evidence |
|---|---|---|
| 15 | Proving you know a secret usually means showing it | Password check: secret crosses the wire, wire marked accent |
| 16 | A zero-knowledge proof moves the secret nowhere | Same diagram, wire carrying a proof, secret staying home |
| 17 | Completeness means an honest prover always convinces | Probability line, honest case at 1 |
| 18 | Soundness means a liar almost never does | Same line, cheating case at epsilon |
| 19 | Zero knowledge means the transcript teaches nothing | Two transcripts, real and simulated, indistinguishable |
| 20 | The simulator is why nothing leaks | Simulator box producing a transcript with no witness input |
| 21 | The simulator cheats by running time backwards | Ordering: challenge first, commitment second |
| 22 | [B] | Blank recovery |
| 23 | Ali Baba's cave is three moves, not one | Cave diagram, three numbered moves |
| 24 | Move one: commit before you know the challenge | The cave, prover inside, path hidden |
| 25 | Move two: the verifier picks after the commitment | Coin flip, both branches drawn |
| 26 | Move three: only knowledge answers both branches | Both exits, one reachable without the word |
| 27 | One round leaves a coin-flip's doubt | 1/2 marked on the probability bar |
| 28 | Forty rounds leave one chance in a trillion | 2^-40 on a log axis, the actual number written |
| 29 | [C] How many rounds for one in a million? | Question |
| 30 | A Sigma protocol is that cave, in algebra | Commit-challenge-response with real group elements |
| 31 | Schnorr proves you know an exponent | The three moves with `t = g^r`, `c`, `z = r + cx` |
| 32 | The verifier checks one equation and learns nothing | `g^z = t y^c` with both sides drawn |
| 33 | Fiat-Shamir replaces the verifier with a hash | Interactive and non-interactive side by side |
| 34 | Hashing the commitment removes the live session | The challenge arrow replaced by a hash box |
| 35 | [C] Why must the hash cover the commitment as well as the statement? | Question |
| 36 | [D] Next: the algebra all of this runs on | Dark divider |

### M2 · The algebra you need (37–58)

| # | Headline (claim) | Evidence |
|---|---|---|
| 37 | A group is a set where one operation never escapes | Closure diagram, the operation table for a tiny group |
| 38 | Clock arithmetic is the group you already know | Clock face, 9 + 5 = 2 mod 12 marked |
| 39 | Exponentiation in a group is repeated stepping | The clock again, `g^5` walked round |
| 40 | Going forward is cheap, going back is not | Two arrows, forward cheap, backward marked accent |
| 41 | That asymmetry is the discrete logarithm problem | `g^x = y`, x boxed as unknown |
| 42 | Square-and-multiply makes forward logarithmic | Trace table, 5 steps for exponent 23 |
| 43 | Brute-force backward is 2^128 steps | Log axis, the two costs plotted |
| 44 | An elliptic curve is a set of points with a chord rule | The curve, P, Q, and P+Q constructed geometrically |
| 45 | Adding a point to itself uses the tangent | Same curve, doubling drawn |
| 46 | Scalar multiplication is that doubling, repeated | `5P` walked out on the curve |
| 47 | Curve points give the same hardness in fewer bits | 256-bit EC vs 3072-bit RSA, bar comparison |
| 48 | A pairing takes two points and returns a number | `e: G1 x G2 -> GT`, three sets drawn |
| 49 | The pairing's whole value is that exponents slide out | `e(aP, bQ) = e(P,Q)^{ab}` with a and b tracked in accent |
| 50 | That identity is how a verifier checks a hidden product | The bilinear step applied to a signature check |
| 51 | Type-3 pairings keep G1 and G2 apart on purpose | Two groups, no isomorphism arrow, the reason labelled |
| 52 | [F] A pairing costs 2.638 ms; a field multiply costs 34 ns | BLS12-381 operation table |
| 53 | A pairing is 77,000 field multiplications | The ratio computed on screen from the previous table |
| 54 | Count pairings first, everything else second | Cost model: 2 pairings dominate 10 scalar mults |
| 55 | [C] Estimate a 10-attribute verification from the table | Question |
| 56 | [B] | Blank recovery |
| 57 | Every symbol you will meet, on one card | The variable key, fixed position, referenced not repeated (RED-06) |
| 58 | [D] Now the signature scheme itself | Dark divider |

### M3 · BBS+ (59–84)

| # | Headline (claim) | Evidence |
|---|---|---|
| 59 | One signature covers the whole attribute vector | 7 attributes, one `sigma` box, not seven |
| 60 | The signature stays constant size as attributes grow | Two vectors of different length, same signature width |
| 61 | Key generation is one secret and one public point | `x` accent, `X = g2^x` |
| 62 | Message generators come from a hash, not a ceremony | `h_k = HashToG1(schema-id || k)`, no setup box |
| 63 | A new schema costs a string, not a circuit | Side by side: circuit + ceremony vs one string |
| 64 | Signing commits to every attribute in one group element | `B = g1 prod hi^mi`, the product built term by term |
| 65 | The signature inverts the secret plus a nonce | `A = B^{1/(x+e)}`, the exponent marked accent |
| 66 | Verification is one pairing equation | `e(A, X g2^e) = e(B, g2)` drawn with both sides |
| 67 | The equation balances only if x built A | Substitution walked through in three aligned lines |
| 68 | [C] Which side of the equation carries the issuer's key? | Question |
| 69 | Raw verification needs every attribute in clear | The same check with all 7 revealed, all marked ink |
| 70 | Reusing A across presentations links them | Two verifiers, same A, correlation arrow accent |
| 71 | Randomising A breaks the link and keeps the proof | `A' = A^r`, distribution independent, check still holds |
| 72 | [B] | Blank recovery |
| 73 | Blinding hides the attributes you do not disclose | Attribute vector, hidden set covered by blinding factors |
| 74 | The disclosed set is a choice made at presentation time | Same vector, three different D choices, three proofs |
| 75 | The proof is a Sigma protocol over a randomised signature | Commit-challenge-response with the BBS+ terms in place |
| 76 | The nonce is what stops a replayed proof | Two sessions, different nonce, replay rejected accent |
| 77 | Proof size grows with what you hide, not what you sign | Plot: proof bytes vs hidden count, flat in schema size |
| 78 | q-SDH says you cannot invert x plus a value you pick | The assumption stated, the challenge tuple drawn |
| 79 | The reduction turns a forger into a q-SDH solver | Simulator box, forgery in, solution out |
| 80 | Choosing e in advance is what makes simulation perfect | Timeline: e fixed before queries |
| 81 | q-SDH buys unforgeability and nothing else | Two properties, one arrow from q-SDH, one from the commitment |
| 82 | Hiding comes from the commitment, proved separately | The second arrow, sourced from Sigma zero-knowledge |
| 83 | [C] Which property fails if the commitment is not hiding? | Question |
| 84 | [D] From primitive to system | Dark divider |

### M4 · The system (85–102)

| # | Headline (claim) | Evidence |
|---|---|---|
| 85 | Four entity classes share one credential shape | Patient, clinician, device, institution over one vector |
| 86 | Issuer, holder, verifier, ledger, and nothing else | The four roles, arrows between, no fifth box |
| 87 | The ledger stores keys, never credentials | Ledger contents listed, credential absent and marked |
| 88 | Each class discloses three fields and hides the rest | Table III as four vectors, disclosed lit |
| 89 | The status index is disclosed because revocation needs it | One field forced open, reason drawn |
| 90 | Hospital B verifies without calling Hospital A | The ten-step flow, the absent call marked |
| 91 | Steps 1 to 3 issue, 4 to 6 present, 7 to 10 verify | The flow segmented on one canvas |
| 92 | Hospital A never learns the check happened | Same flow, the missing back-channel marked accent |
| 93 | [C] What does Hospital B learn about the clinician? | Question |
| 94 | Revocation asks a question selective disclosure forbids | Set membership vs hiding, the contradiction drawn |
| 95 | An accumulator proves non-membership with a witness | Accumulator value, witness, the update burden shown |
| 96 | [F] Witness updates cost the client every revocation event | UPPR artifact generation timing |
| 97 | A status list is one bit at one index | The bitstring, one bit marked, the fetch drawn |
| 98 | 100,000 credentials fit in 12.5 kilobytes | The size computed, compared to one photo |
| 99 | Small lists leak; the spec sets 131,072 as the floor | Anonymity set size vs list length |
| 100 | [F] The Bloom cascade is the third option | UPPR three-layer cascade figure |
| 101 | Unlinkability and abuse reporting are the same knob | The tension drawn as one dial, both ends labelled |
| 102 | [D] Three extensions, three unsolved problems | Dark divider |

### M5 · Extensions (103–122)

| # | Headline (claim) | Evidence |
|---|---|---|
| 103 | One issuer key means one compromised administrator | Single key, forged credential path accent |
| 104 | Shamir splits a secret into shares that reveal nothing | Degree-1 polynomial, 2 points determine, 1 does not |
| 105 | Any t shares rebuild the line; t-1 leave it free | Two plots: one point with infinite lines, two with one |
| 106 | Distributed key generation means nobody ever holds x | DKG: shares only, no reconstruction box |
| 107 | Lagrange recombination works for sums, not inverses | `1/(x+e)` marked accent, the sum path crossed out |
| 108 | That non-linearity is why threshold BBS+ is a paper | The blocked step, citation to 2023/602 |
| 109 | [F] Threshold issuance costs milliseconds, not seconds | Threshold BBS+ runtime figure |
| 110 | Verification cannot tell a committee from one signer | Same equation, same key, unchanged |
| 111 | [C] Why does the verifier need no change at all? | Question |
| 112 | Some devices cannot compute one pairing, ever | Implantable RAM budget vs G1 point size |
| 113 | A gateway proves on the device's behalf | Device, gateway, verifier, two proof links |
| 114 | The device only computes a MAC | Symmetric path drawn, no curve arithmetic |
| 115 | The verifier checks two links or rejects | The conjunction, both arrows required |
| 116 | A compromised gateway forges only inside its ward | Blast radius bounded, manufacturer key still binding |
| 117 | BBS# removes pairings from the wallet entirely | Pairing-free variant, secure element in the path |
| 118 | [F] The wallet does 1.3 ms; the secure element does 69 | BBS# device timing table |
| 119 | Hardware custody costs more than the cryptography | The 69 ms broken out against the 1.31 ms |
| 120 | Three device tiers, not two | T1/T2/T3 table, gateway confined to T3 |
| 121 | Reveal-or-hide cannot say "firmware at least v2.3" | The predicate gap drawn on one attribute |
| 122 | A fixed-size circuit adds ranges without adding schemas | Shared Pedersen commitment between the two systems |

### M6 · Accountable break-glass (123–150)

| # | Headline (claim) | Evidence |
|---|---|---|
| 123 | [D] The control this design cannot satisfy | Dark divider |
| 124 | A doctor sometimes must read a record they cannot access | The clinical scenario, one blocked arrow |
| 125 | HIPAA calls emergency access Required, not Addressable | The regulation text, the word Required marked |
| 126 | Audit controls are Required in the same section | 164.312(b), same status |
| 127 | Unlinkable presentation means nobody knows who broke in | The two requirements colliding on one diagram |
| 128 | This is a compliance failure, not a missing feature | The gap stated as a structural claim |
| 129 | [C] Can a status list tell you who used a credential? | Question |
| 130 | Revealing identity in emergencies throws away the design | Naive fix one, drawn and crossed |
| 131 | A single trusted opener is the key you just removed | Naive fix two, drawn and crossed |
| 132 | [F] PAPR opens credentials, but an authority starts it | PAPR ideal functionality figure |
| 133 | [F] Traceable credentials trace, but not on emergency | Traceable AC overview figure |
| 134 | Break-glass literature has no cryptography in it | The four-row prior-work table |
| 135 | Normal presentations stay exactly as they were | `bg=0`, Equation 8, nothing added |
| 136 | Emergency presentations carry a sealed identity | `bg=1`, the three objects laid out |
| 137 | Verifiable encryption seals the DID to a committee key | `C = VEnc(pk_audit, m_DID; r)` drawn |
| 138 | A linking proof binds the seal to the signed attribute | Shared Pedersen commitment across both relations |
| 139 | The verifier learns that a seal exists, not whose | What the verifier sees, identity absent |
| 140 | Opening needs a quorum, and opens one event | t-of-n, one event lit, the rest sealed |
| 141 | [B] | Blank recovery |
| 142 | Snooping is frequent, not dramatic | The abuse pattern, frequency histogram |
| 143 | A degree-k polynomial hides its constant term from k points | The polynomial, k points, infinitely many curves |
| 144 | The k+1st point collapses it to one curve | Same plot, one more point, the curve determined |
| 145 | The constant term is the holder's secret key | `f(0) = sk_H`, marked accent |
| 146 | Each emergency publishes one point on that curve | Invocation j -> (x_j, y_j), drawn on the plot |
| 147 | The sixth break-glass in a day deanonymises you | k=5, the sixth point, recovery automatic |
| 148 | No authority acts; the arithmetic acts | The absent committee, marked as absent |
| 149 | [C] Why does k=5 not leak anything at all? | Question |
| 150 | Four properties, and P1 is the one that matters | P1..P4 stated, P1 marked |

### M7 · Verdict (151–158)

| # | Headline (claim) | Evidence |
|---|---|---|
| 151 | [D] What the paper gets wrong today | Dark divider |
| 152 | Reference 23 is Shamir, and Shamir is not threshold BBS+ | The citation, the actual paper, the mismatch accent |
| 153 | Two references are never cited in the body at all | The 24-reference usage count, two at zero |
| 154 | The notebook adds coordinates and calls it a curve | The seven lines of mock, the real operation beside |
| 155 | Every plotted millisecond measures Python, not crypto | The claim, the consequence |
| 156 | Normal path pays zero; only emergencies pay delta | The measurement plan, the one number to report |
| 157 | Cut the range predicates to make room | The trade, stated as a trade |
| 158 | Fix the citation first; it takes twenty seconds | The single highest-value action |

---

## 6. Pacing audit of the spine

| Property | Target | Planned |
|---|---|---|
| Total slides | >= 130 | 158 |
| Checkpoints | 1 per 5–7 content | 12 |
| Dark dividers | 1 per module | 8 |
| Blank recovery | after hard passages | 5 |
| Extracted figures | evidence only | 12 |
| Topic-phrase headlines | 0 | 0 |
| Slides with no figure | 0 | 0 |

Checkpoint positions: 12, 29, 35, 55, 68, 83, 93, 111, 129, 149, and two inside M6. Every
one lands after a hard idea, never after an easy one. Blank recovery at 22, 56, 72, 141 and
one more if the simulator passage tests long.

---

## 7. What would make this deck fail

Written down so it can be checked at the end rather than discovered by the audience.

1. **Slide 53 does the arithmetic the audience should do.** The 77,000 ratio is the payoff
   of slide 52. If I print it rather than deriving it live, the checkpoint at 55 has
   nothing left to test. Keep the derivation on the slide and the answer in the notes.
2. **M2 could swallow the deck.** Twenty-two slides on group theory in a paper defence is
   defensible only because X5 and X6 need it. If it slips past 24 slides, cut the elliptic
   curve geometry and keep only the cost table.
3. **M6 is the contribution and could turn into advocacy.** The weakness slides are not
   optional. If the section ends without stating that verifiable encryption is expensive
   and that k is a lockout risk, the section is a pitch and not a result.
4. **The prior-work table at 134 must not overclaim.** Novelty is moderate-to-high, not
   established. The slide says what was searched and what was not.
5. **The regulation slides could drift into legal advice.** They state what the text says
   and what the design does. Nothing further.
