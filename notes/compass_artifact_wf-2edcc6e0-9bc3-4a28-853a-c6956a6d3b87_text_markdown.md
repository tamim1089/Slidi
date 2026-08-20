# Zero-Knowledge Entity Authentication in Healthcare: A Gap Analysis and a Defensible Conference Contribution for ICASF 2027

## TL;DR
- **The single strongest paper is NOT "ZK-LassoLock." It is a formal characterization of the *Revocation Trilemma* — freshness vs. unlinkability vs. availability — for ZKP-based authentication of healthcare *providers and institutions*, accompanied by a concrete protocol whose epoch parameter makes the tradeoff explicit and tunable, with a healthcare-specific "no false provider lockout" guarantee, benchmarked against an honest baseline.** This gap is provably real, theory-light enough to prove yet system-heavy enough to build a credible proof-of-concept by July 31, and it salvages the only defensible kernel of the Gemini idea (revocation) while discarding its false claims.
- **The "ZK-LassoLock" architecture is technically incoherent on all three points you flagged and should be abandoned as the centerpiece:** (a) Jolt/Lasso is a RISC-V *execution-trace* zkVM whose current prover needs 28–58 GB of RAM and takes 2.7 s (SHA2) to 83 s (ECDSA) *on a 192 GB-RAM RTX 5090 desktop* — sub-50 ms on mobile ARM is off by two-to-four orders of magnitude and is falsifiable in a single citation; (b) the notes conflate sparse-Merkle non-membership proofs with Lasso lookup arguments, which are different primitives; (c) a 60-second Merkle-root broadcast *reintroduces* exactly the staleness window the design claims to eliminate.
- **The problem is large and real.** The June 2025 U.S. National Health Care Fraud Takedown charged 324 defendants over $14.6 billion in intended loss; one transnational ring ("Operation Gold Rush") exploited the stolen identities of more than one million Americans to submit $10.6 billion in claims; and a single telehealth operation (Medvi) used 800+ AI-generated fake-doctor pages to reach $401 million in revenue. Entity *authenticity* — not patient privacy — is the under-served niche.

## Key Findings

**1. The 2023–2026 state of the art is patient-centric, not provider/entity-centric.**
- **Health-zkIDM** (Bai, Hu, He, Fan & An, *Sensors* 2022, 22(20):7716, Kunming University of Science and Technology) deploys client-side ZKP on Hyperledger Fabric and reports throughput "higher than 400 TPS in Caliper." It requires a per-circuit trusted setup, stores proof artifacts on-chain, and offers no real-time revocation or anti-impersonation mechanism for providers.
- The **PLOS One ZKP biometric e-health scheme** (Mao, Zhou, Zhao, Chen et al., *PLOS One* 2025, DOI 10.1371/journal.pone.0324289) uses Pedersen vector commitments plus multimodal cancelable biometrics, with stable proving/verification of ~78 ms / ~140 ms. It is patient-anonymity-focused and has *no revocation* mechanism.
- **BANZKP** (Khernane et al., 2016) and **BAN-GZKP** (Bu & Potop-Butucaru, arXiv 1802.07023) target WBAN sensor-node authentication and have been repeatedly broken (replay, DDoS, node compromise, impersonation — see "Enhanced BAN-GZKP," IEEE 2020).
- The **Nature *Scientific Reports* ZK-rollup healthcare works** (Ma et al., 2024, s41598-024-62292-9; and the 2026 layer-2 rollup/IPFS paper s41598-026-35289-9) optimize data-exchange throughput, not entity authentication.
- **Verdict:** none of these solve real-time, privacy-preserving *revocation of provider/institution credentials* — the precise pain point behind impersonation fraud.

**2. Revocation is the genuine open problem, and a trilemma is implicit across the literature but never formally named for healthcare.**
- **zk-creds** (Rosenberg, White, et al., IACR ePrint 2022/878; IEEE S&P 2023) uses Merkle-tree set membership with Groth16.
- **CRSet** (Hoops, Gebele & Matthes, TU Munich, arXiv 2501.17089, 2025) uses padded Bloom-filter cascades on Ethereum blob transactions to protect issuer metadata, but is for *non-anonymous* credentials and costs ~1 MB per issuer.
- **zkToken** (arXiv 2509.11934, 2025) lets holders time-limit revocation checks via ZK non-membership in a blacklist.
- **UPPR: Universal Privacy-Preserving Revocation** (IACR ePrint 2025/1919) formalizes privacy requirements (no linking across presentations, holder-controlled disclosure).
- **Buccafurri & Licciardi** ("Towards Privacy-Preserving Revocation… with Time-Flexibility," arXiv 2503.22010, 2025) explicitly trade *freshness* against *untraceability* and note that fully-untraceable schemes (STA) suffer "limited freshness" and heavy holder bandwidth.
- The wall is consistent: you cannot simultaneously maximize **(i) freshness / real-time revocation, (ii) unlinkability across holder + verifier + issuer, and (iii) availability / no false lockout**. No paper states this as a named, formal trilemma specific to healthcare entity authentication. **This is the opening.**

**3. Post-quantum: STARKs are transparent and quantum-plausible but heavy on mobile.**
- **zk-DASTARK** (Ullah et al., *Computers & Electrical Engineering* 2025, S0045790625000321; Queen's University Belfast) couples zk-STARK with ML-DSA (CRYSTALS-Dilithium, FIPS-204), reporting <60 ms proof generation and <10 ms verification on a server for a healthcare-insurance DApp on IOTA.
- **Quantum-Resistant Identity Management via ZK-STARKs and Decentralized Storage** (IIETA 2025, fid 172986) combines STARKs + IPFS + blockchain.
- Empirically (arXiv 2512.10020, "A Comparative Analysis of zk-SNARKs and zk-STARKs"): Groth16 ≈ 55.47 ms proof generation on an M1 vs. zk-STARK ≈ 3,809 ms on the same M1 — STARK proving is ~70× slower, and STARK proofs are 42–165 KB vs. Groth16's ~192–200 bytes. **Implication:** transparency/PQ-resistance buys you no trusted setup at the cost of proof size and mobile prover latency.

**4. Cross-institutional unlinkability is partially solved; trust binding in FHIR is not.**
- **BLS-MT-ZKP** (Bećirović Ramić, Prazina, Pozderac, Turčinhodžić Mulahasanović & Mrdović, University of Sarajevo; *IEEE Access* 2024, arXiv 2402.15447) combines BLS signatures + Merkle hash trees + Bulletproofs/Pedersen commitments for selective disclosure meeting ETSI multi-show-unlinkability, combined presentations, and holder binding.
- **SMART-on-FHIR / OAuth 2.0** (HL7 SMART App Launch + Backend Services; OAuth 2.0 RFC 6749) leaves six things unspecified — notably *trust framework / establishing trust between parties* — which UDAP addresses separately. There is **no native cryptographic provider-authenticity binding** at the token-exchange step. This is the natural integration seam for a ZKP contribution.

**5. The zkML hybrid is conceptually attractive but too heavy for per-authentication use today.**
- zkML can prove an inference is correct without revealing model or inputs (EZKL/Halo2; survey arXiv 2502.18535). **Jolt Atlas** (arXiv 2602.17452) proves a ~250k-parameter nanoGPT in 14 s on an M3 Max vs. ezkl's 237 s — impressive, but seconds-scale. For real-time provider-impersonation anomaly detection on each authentication, this latency and the large reviewer-attack surface (model-extraction, membership-inference) make it a weak primary contribution.

**6. Implementation-attack literature to preempt reviewer objections.**
- "Frozen Heart" Fiat-Shamir vulnerabilities (Trail of Bits, 2022); the ZKP vulnerability taxonomy (IACR ePrint 2024/514); under-constrained-circuit analysis (Wen et al., USENIX Security 2024); MTZK ZK-compiler bug-finding (NDSS 2025); and the **NIST WPEC 2024** ZKP session (CSRC, Sep 26, 2024 — including Lysyanskaya on anonymous credentials and the EUDI wallet, and the BBS+ eIDAS 2.0 talk). A dedicated soundness section citing these is mandatory at a security venue.

**7. Benchmarks decisively kill the Lasso/Jolt mobile claim.**
- Per **Fenbushi**'s standardized benchmark ("Benchmarking zkVMs," Aug 2025), run on Ubuntu 24.04 with 192 GB RAM and an NVIDIA RTX 5090: Jolt **SHA2-2048 = 2.7 s (CPU); ECDSA = 83 s (GPU); 100 ETHTransfer = 82 s (GPU)**; peak prover RAM **28 GB (Fibonacci) to 58 GB (ECDSA)**, with **128 GB+ recommended** for complex programs. Jolt's bottleneck is "Lasso's Sumcheck protocol and Spartan proof generation," and memory comes from "the Multivariate Polynomial Extension (MLE) construction for lookup tables."
- Per **a16z crypto** ("Building Jolt," Apr 2024): "the Jolt prover (on the M3 Max) proves a program as fast as a 100kHz processor — over twice the on-board computing power of the Apollo 11 mission. For a more humbling comparison, that's about 150x slower than a TI-84 graphing calculator." Mobile proving is an explicitly *future* target ("will enable proving on… mobile phones… under 2 GB of RAM" — forward-looking). **No mobile/ARM/iOS/Android/WASM Jolt prover benchmark exists.**

## Details

### Adjudicating "ZK-LassoLock," concern by concern

**(a) Is Jolt/Lasso appropriate, and is sub-50 ms mobile realistic? No, on both counts.**
Jolt is a *zkVM*: it proves correct execution of RISC-V instruction *traces*, and Lasso (the lookup argument) does the bulk of the prover work over decomposable tables. A credential check is a small *fixed circuit* (a Merkle path + a signature verification + a freshness binding). Using a zkVM for it means paying for general-purpose VM machinery — memory checking, instruction encoding, trace commitment — to prove something a hand-written arithmetic circuit handles in milliseconds. The numbers above show sub-50 ms mobile proving is not "optimistic"; it is two-to-four orders of magnitude beyond current published reality, on hardware (desktop/server, 28–58 GB RAM) no phone approaches. A reviewer falsifies the claim with the a16z "100kHz processor / 150× slower than a TI-84" line. **Verdict: indefensible as stated.**

**(b) The Merkle-vs-Lasso conflation is a real category error.**
A sparse-Merkle *non-membership* proof shows a leaf is empty via an authentication path to a published root — it is the opening of a position-binding *vector commitment*. A *Lasso lookup* proves a committed value equals some entry of a (possibly enormous, structured) table — it is a *relation argument*. "Proving non-membership in a revocation registry via Lasso" mixes the two. You can legitimately *reframe* revocation as "prove membership of the still-valid set" (which is what zk-creds-style designs do) and implement that membership check with a lookup — but that is a different architecture, and you must say precisely which one you mean. **Verdict: incoherent as described; choose one primitive and specify it.**

**(c) The 60-second broadcast is the staleness window, restated.**
If the verifier checks non-revocation against a root refreshed every 60 s, a provider revoked at time *t* still authenticates until the next root at *t*+60 s. That is exactly the freshness gap the design claims to remove. This is not fatal to *all* designs — every practical revocation system has an epoch — but it is fatal to the *marketing*. The intellectually honest move is to make the epoch a first-class, formally-stated parameter and bound the exposure window, which is precisely what the Trilemma framing forces you to do.

### Why the Trilemma direction beats the alternatives (ranked)
- **(ii) Revocation Trilemma + protocol — RECOMMENDED.** Highest defensibility: the gap is demonstrably real (every surveyed scheme sacrifices one corner; no healthcare-specific formalization exists), it satisfies all three professor constraints (healthcare, ZKP, entity authentication), and it converts the salvageable kernel of ZK-LassoLock (revocation) into a rigorous result.
- **(iii) Transparent PQ STARK scheme — strong second, but largely done.** zk-DASTARK and IIETA 2025 already cover "transparent, post-quantum healthcare ZKP," so novelty would be incremental. Use STARK/PLONK as *one arm* of the Trilemma protocol's comparison, not the whole paper.
- **(v) Cross-institutional unlinkable auth with real-time revocation — fold in.** This is essentially a deployment instance of the Trilemma protocol; make it the worked scenario (provider authenticating across hospitals/borders).
- **(iv) zkML anomaly + ZKP — defer.** Too slow for per-authentication latency today; high reviewer-attack surface.
- **(i) Honest Lasso revocation — negative result only.** Valuable as a one-subsection cautionary tale ("why a zkVM is the wrong tool"), weak as a standalone paper.

### The recommended contribution — full specification
**Working title:** *The Revocation Trilemma in Zero-Knowledge Provider Authentication for Healthcare: A Formal Characterization and a Freshness-Bounded Transparent Protocol.*

**Precise gap closed.** (1) A falsifiable, formal statement — under an explicit adversary model (colluding issuer+verifier, network observer, malicious holder) — that no scheme can simultaneously maximize freshness, full unlinkability, and availability, with each corner achievable only by conceding another. (2) A protocol that makes the tradeoff a *tunable* parameter ε (epoch length) and adds a healthcare-specific availability guarantee: an offline/positive-confirmation fast-path so a legitimate provider is never falsely locked out during emergency care even if the registry is briefly unreachable.

**Core technical mechanism.**
- Provider credentials issued as **BBS+ / CL-style anonymous credentials** (ZK-friendly, multi-show unlinkable, selective disclosure — aligned with the NIST WPEC 2024 BBS direction).
- Revocation via a **transparent accumulator** published per epoch: a sparse-Merkle tree (trapdoorless, decentralization-friendly) or a universal RSA/bilinear accumulator with non-membership witnesses (Camenisch–Lysyanskaya / Li–Li–Xue lineage).
- The provider proves in zero knowledge, in one presentation: (i) possession of a valid issuer signature over a `Practitioner`/`PractitionerRole` credential, AND (ii) non-revocation against the *current epoch root*, AND (iii) binding to a verifier-supplied **fresh nonce + context hash** that pins the proof to time, terminal identity, and FHIR `aud`/scope — defeating replay and cross-domain linking.
- Implement the ZK statement in **two proof systems** for an honest comparison: Groth16 (smallest proof, trusted setup) and a **transparent** system (Halo2/PLONKish or a STARK library; no setup, PQ-plausible). Report both.

**System architecture.** Issuer/registry (state medical board or hospital credentialing office) → per-epoch accumulator published to a transparent append-only log → provider wallet (stores credential + witness, generates presentations) → verifier (EHR/telehealth gateway). **Integration point:** the ZK presentation gates the **SMART-on-FHIR / OAuth 2.0** token exchange — a valid proof is required before the access token is issued; the context hash binds to the FHIR `aud` and requested scopes; UDAP handles inter-organization trust establishment; HIPAA minimum-necessary is enforced through selective disclosure.

**Honest weaknesses and how to defend them.**
1. *Per-epoch witness updates cost holder bandwidth/compute.* Defend with epoch tuning and CRSet-style batched publication; quantify the cost curve.
2. *Any ε > 0 leaves a bounded staleness window.* Defend by formalizing ε and offering the optional online positive-confirmation fast-path for high-risk actions (e.g., prescribing controlled substances), trading a little privacy for freshness exactly where the stakes justify it.
3. *Groth16 needs a trusted setup.* Defend by shipping and benchmarking the transparent variant alongside it.
4. *Implementation soundness.* Preempt Frozen Heart / under-constrained-circuit / ZK-compiler-bug attacks with a documented Fiat-Shamir transcript, full input constraints, and a circuit audit checklist citing USENIX Security 2024, NDSS 2025, and IACR 2024/514.

**Feasible proof-of-concept by July 31 (and what NOT to promise).**
- Build the credential + non-revocation circuit in **Circom + snarkjs (Groth16)** and again in a **transparent** system (Halo2 or a STARK lib) for head-to-head comparison.
- Implement a **sparse-Merkle accumulator** with epoch publication and witness updates.
- Wire a **mock SMART-on-FHIR verifier** (HAPI FHIR server + an OAuth 2.0 authorization server) that consumes the proof and issues a scoped token.
- Benchmark **prove time, verify time, proof size, and witness-update cost across epoch sizes**, on a laptop and a real phone via **WASM** — and report results honestly. **Do NOT claim sub-50 ms; report what you measure**, and include an explicit "why we did not use Jolt" subsection with the Fenbushi/a16z numbers as justification (a genuine, citable contribution).
- Healthcare-tech integration to demonstrate: SMART App Launch + Backend Services, OAuth 2.0 PKCE, HL7 FHIR `Practitioner`/`PractitionerRole` as the credential schema, UDAP for trust, selective disclosure for minimum-necessary.

## Recommendations
1. **Adopt direction (ii).** Build the paper around the Revocation Trilemma; demote Lasso/Jolt to a single "wrong-tool" subsection that turns your concern into a citable negative result.
2. **Ship the dual-proof-system PoC** (Groth16 + transparent) with a SMART-on-FHIR verifier and a real-phone WASM benchmark by July 31. Benchmark honestly; let measured numbers, not aspirations, carry the empirical section.
3. **Include a dedicated soundness/implementation-flaw section** citing Frozen Heart, USENIX Security 2024, NDSS 2025 MTZK, IACR 2024/514, and NIST WPEC 2024 — reviewers at a security venue will probe exactly here.
4. **Thresholds that would change the plan:** (a) if a peer-reviewed mobile/streaming Jolt prover benchmark appears under ~200 ms and <2 GB RAM, revisit a zkVM-based design; (b) if a formal healthcare *revocation trilemma* is published before your submission, pivot the novelty to the cross-institutional/cross-border deployment angle (v) and the emergency-availability fast-path; (c) if zkML provers reach sub-100 ms for a small anomaly model, reconsider the hybrid (iv) as a secondary contribution.

## Caveats
- Several Jolt "mobile" and "2 GB RAM" statements are **forward-looking aspirations, not measured results** — never cite them as achievements; cite the measured Fenbushi/a16z figures instead.
- The **"Trilemma" must be a formal tradeoff under stated adversary assumptions**, with at least an informal impossibility/optimality argument — not a slogan — or reviewers will reject it as buzzword framing. Be careful not to overclaim a hard impossibility theorem if you can only prove a tradeoff bound; state precisely which you have.
- "Transparent post-quantum healthcare ZKP" **alone is not novel** (zk-DASTARK 2025; IIETA 2025). Novelty must come from the revocation formalization plus the healthcare availability guarantee and the FHIR/OAuth integration.
- **Vendor and VC blog benchmarks** (a16z, Aztec, Fenbushi) are not peer-reviewed; corroborate against IACR ePrint / arXiv where possible, and label them as such in the paper.
- The DOJ takedown figures are *intended-loss* and *alleged* amounts (defendants presumed innocent); cite them as the scale of the threat surface, not as proven losses, and note that not all of the $14.6B is attributable to authentication failures specifically — use the impersonation-specific cases (Operation Gold Rush's 1M+ stolen identities; the 800+ fake-doctor Medvi pages; AI-generated fake beneficiary consent recordings in the $703M Illinois case) to tie the motivation tightly to *entity authentication*.

# Caveat Reduction Addendum
### Reducing the open caveats of the ICASF 2027 gap analysis by grounding each in pre-existing, citable methods

This addendum takes the five caveats flagged at the end of the main gap-analysis report and, for each, identifies prior published work that *reduces* the risk — either by giving us a formal result to stand on, a measured benchmark to replace a vendor blog, or a building block that de-risks implementation. Where a caveat cannot be fully eliminated, the residual risk is stated honestly so it can be pre-empted in the paper rather than discovered by a reviewer.

**Net effect:** four of the five caveats drop from "open risk" to "grounded and defensible." The fifth (a hard three-way impossibility theorem) is downgraded to a bounded, honest claim. The single most important consequence is a corrected, *defensible* performance target — **sub-second proving and tens-of-milliseconds verification on a real phone**, not the indefensible sub-50 ms figure from the Gemini notes.

---

## Caveat 1 — "Jolt mobile / 2 GB RAM claims are aspirations, not measured results"

**Original concern.** The architecture's headline number (sub-50 ms mobile proving) rested on forward-looking vendor statements, not measurements. A reviewer falsifies it instantly.

**What prior work now lets us say instead.** We no longer need Jolt or any aspiration. The exact primitives we recommend have been *measured on real mobile/embedded hardware* in peer-reviewed and preprint work:

- **SmartphoneDemocracy** (Kubica et al., arXiv 2507.09453, 2025) benchmarks **BBS signatures + Groth16** — our proposed credential-plus-proof stack — on mobile-class hardware using Android Rapidsnark and a Raspberry Pi reference. BBS operations run in milliseconds, and generating the Groth16 zero-knowledge proof for the vote transaction took under one second on the test hardware, with verification times consistently in the low milliseconds. This is direct evidence that *our* design is mobile-feasible at sub-second latency.
- **FibRace** (Malatrait & Sirac, KKRT Labs / Hyli, arXiv 2510.14693, 2025) is the largest mobile-proving study to date — 2,195,488 proofs generated by 6,047 players across 99 countries on 1,420 unique device models over three weeks. Its finding: most modern smartphones can complete a proof in under 5 seconds, confirming that mobile devices are now capable of producing zero-knowledge proofs reliably without remote provers or specialized hardware, with performance correlated to RAM and SoC and devices with at least 3 GB of RAM proving stably. This gives us an empirical *population-level* baseline to calibrate expectations across the device range a hospital actually deploys.
- **VehiclePassport** (arXiv 2509.06133, 2025) reports a small Groth16 credential circuit at ~22 ms proof generation on a 6-core CPU and under 5 ms verification, with SnarkPack batching 8,192 proofs in ~33 ms — corroborating that purpose-built (non-zkVM) circuits live in the tens-of-milliseconds regime on commodity CPUs.

**Residual risk.** Sub-second is achievable for a *small, hand-built* circuit (one Merkle/accumulator non-membership path + one signature relation + context binding). It is **not** achievable by routing the same logic through a general-purpose zkVM such as Jolt, whose measured cost is seconds-to-minutes with 28–58 GB prover RAM on a desktop/server. The defensible move is therefore explicit in the paper: build the circuit directly (Circom/gnark/Halo2), state the target as sub-second-on-mobile, and include the one-paragraph "why not a zkVM" justification using the Fenbushi/a16z numbers from the main report.

---

## Caveat 2 — "The Trilemma must be a formal tradeoff, not a slogan"

**Original concern.** Calling freshness × unlinkability × availability a "trilemma" is rejectable as buzzword framing unless it rests on a formal result.

**What prior work now lets us say instead.** The three *pairwise* tensions are each independently documented in the cryptographic literature; our contribution is to unify them onto three axes and specialize them to healthcare provider authentication — not to invent the tensions from scratch.

- **Unlinkability vs. communication/efficiency is a proven lower bound.** Baldimtsi, Camenisch, Dubovitskaya, Lysyanskaya, Reyzin, Samelin & Yakoubov, *"Accumulators with Applications to Anonymity-Preserving Revocation"* (IACR ePrint 2017/043; IEEE EuroS&P 2017) — authored by the people who defined anonymous credentials — contains a Lower Bound on Total Communication in Negative Accumulators, alongside their communication-optimal Braavos construction. A negative (non-membership) accumulator is exactly the privacy-preserving "prove-this-credential-is-not-revoked" primitive, so this is a formal bound on the cost corner of our trilemma, from a top-tier venue.
- **Freshness vs. unlinkability is an explicitly characterized tradeoff.** Buccafurri & Licciardi, *"Towards Privacy-Preserving Revocation of Verifiable Credentials with Time-Flexibility"* (arXiv 2503.22010; IEEE 2025) frames the design space precisely around the holder restricting verifier access over time, noting that designing a robust and practical method for verifiable-credential revocation that ensures the impossibility for both Issuer and Verifier to track information regarding the Holder is still an open problem, and that fully-untraceable schemes pay for it in freshness and holder bandwidth.
- **The availability corner is instantiated by a concrete scheme.** Hölzl, Roland & Mayrhofer, *"Disposable Dynamic Accumulators: toward practical privacy-preserving mobile eIDs with scalable revocation"* (Springer *Int. J. Inf. Secur.* 2019) achieves offline operation — its scheme preserves unlinkability and anonymity of the eID holder even beyond revocation and does not require online connectivity to a trusted party for verification and revocation checks — but it does so by pre-loading a *bounded* number of PRF-derived one-time tokens, so that when the upper bound is reached, the secure element is no longer able to create proofs for further unlinkable verifications until it re-syncs. This is not a counterexample to the trilemma; it is the trilemma made concrete — offline availability and unlinkability purchased at the cost of bounded freshness.
- **Privacy itself has a recent formal framework to cite.** *UPPR: Universal Privacy-Preserving Revocation* (IACR ePrint 2025/1919) formalizes the privacy goals (no cross-presentation linking, holder-controlled disclosure, hiding the count of revoked credentials) we adopt as the unlinkability axis.

**Residual risk (state this honestly in the paper).** What is *novel* is the **named three-axis framing and its specialization to healthcare provider/institution authentication** — none of the surveyed works names a three-way trilemma. What is *not* claimed is a brand-new hard impossibility theorem. Claim what you can prove: the pairwise lower bound/tradeoff results above, composed into an **optimality/tradeoff characterization** showing every existing scheme sits at one corner. Do **not** assert "it is mathematically impossible to have all three" unless you actually prove it; assert "no known scheme achieves all three, and the following lower bounds explain why," which is both true and defensible.

---

## Caveat 3 — "Transparent post-quantum healthcare ZKP is not novel on its own"

**Original concern.** zk-DASTARK (2025) and the IIETA STARK+IPFS identity work already occupy "transparent, post-quantum, healthcare ZKP," so a PQ angle alone is incremental.

**What prior work now lets us say instead — and what to claim.** Recent work clarifies *where* the real difficulty sits, which both sharpens our novelty and protects us from over-claiming:

- **The post-quantum bottleneck is the in-circuit signature, not the proof system.** *ZK-ACE: Identity-Centric Zero-Knowledge Authorization for Post-Quantum Blockchain Systems* (arXiv 2603.07974, 2026) shows that embedding lattice signature verification inside a ZK circuit significantly inflates the constraint count and prover cost; even with an optimal transparent proof system, embedding lattice-based signature verification into a ZK circuit still requires expressing high-dimensional polynomial arithmetic such as NTTs and non-native modular reductions as arithmetic constraints, yielding circuits on the order of millions of constraints. This means a *fully* post-quantum, mobile, sub-second ZK credential is not currently realistic — a falsifiable claim we must avoid.
- **Therefore PQ is future-work, positioned honestly.** Our recommended mobile-feasible instantiation uses BBS+ (pairing-based, not PQ) with a Groth16 or transparent SNARK; we report the transparent variant to remove the trusted setup, and we *discuss* the PQ migration with the ZK-ACE constraint-cost caveat rather than claiming PQ as a delivered feature. This is more defensible than zk-DASTARK's posture, because we are explicit that PQ-signature-in-circuit is the open cost.

**Residual risk.** "Transparent (no trusted setup)" is genuinely deliverable and worth reporting; "post-quantum end-to-end on mobile" is not, today. Keep novelty anchored on the revocation-trilemma formalization, the no-false-lockout availability guarantee, and the FHIR/OAuth integration — with transparency as a concrete feature and PQ as a costed roadmap item.

---

## Caveat 4 — "Vendor and VC blog benchmarks are not peer-reviewed"

**Original concern.** The main report leaned on a16z, Aztec, and Fenbushi blog numbers.

**What prior work now lets us say instead.** Every load-bearing performance figure can now be sourced from arXiv/IACR rather than vendor marketing:

- Mobile/embedded proving baselines: **FibRace** (arXiv 2510.14693) and **SmartphoneDemocracy** (arXiv 2507.09453).
- Small-circuit Groth16 latency and batching: **VehiclePassport** (arXiv 2509.06133).
- Prover-stack methodology (SnarkJS/WASM vs. Rapidsnark C++): **Hermes Seal** (arXiv 2603.26343), which uses SnarkJS as a JavaScript/WebAssembly reference reflecting a general-purpose CPU-only Groth16 prover, and Rapidsnark with assembly-level optimizations, to quantify the gains from low-level optimization — a clean template for our own laptop-vs-phone-vs-WASM benchmark table.
- Proof-system properties (Groth16's 192-byte proofs and trusted-setup dependence; the field's move away from circuit-specific setups): **zkSpeed** (IACR ePrint 2025/620), which notes Groth16 produces very short 192-byte proofs and millisecond verification independent of computation size, but relies on a circuit-specific trusted setup whose compromise allows false statements, which is why Zcash and others moved away from circuit-specific trusted-setup protocols.
- SNARK-vs-STARK quantitative comparison: the comparative-analysis paper (arXiv 2512.10020) cited in the main report.

**Residual risk.** Keep the Fenbushi zkVM numbers and a16z's "100 kHz / 150× slower than a TI-84" line **only** as corroboration for the "why not a zkVM" argument, explicitly labeled as non-peer-reviewed industry benchmarks. They are persuasive and directionally consistent with the academic sources, but should never be the sole support for a claim.

---

## Caveat 5 — "DOJ takedown figures are intended-loss / alleged amounts"

**Original concern.** The $14.6 B headline is intended-loss and alleged (defendants presumed innocent), and not all of it is attributable to authentication failure specifically.

**Why this is a framing caveat, not a reducible technical one.** No "pre-existing method" fixes a motivational statistic; the fix is precise wording. Cite the figure as the *scale of the threat surface*, not proven loss, and tie motivation to the *impersonation-specific* sub-cases (the transnational ring that exploited 1M+ stolen identities to submit ~$10.6 B in claims; the telehealth operation using hundreds of AI-generated fake-doctor pages; AI-generated fake beneficiary-consent recordings). Those sub-cases are specifically *entity-authentication* failures, which is exactly what the paper addresses — so they motivate the work without over-claiming.

**Supporting context worth one sentence.** The provider-side gap is real in the literature too: the most-cited recent healthcare-ZKP work remains patient/consent-centric — e.g., the MDPI *Bioengineering* 2025 "Ethical AI in Healthcare" prototype does SSI registration, Merkle-tree anchoring and proof verification, and smart-contract consent issuance and revocation, but does not include a full hospital-scale pilot deployment. That reinforces, with a current citation, that real-time *provider* authenticity with privacy-preserving revocation is the under-served niche.

---

## Bonus: prior work also de-risks the build itself

Beyond the caveats, the same literature hands us vetted building blocks, shrinking implementation risk for the July 31 proof-of-concept:

- **Accumulator constructions to choose from:** Braavos / ARC (IACR 2017/043); the classic bilinear-map dynamic accumulator (Camenisch–Lysyanskaya, CRYPTO 2002); **EVOKE**, an ECC-based accumulator built for limited-connectivity devices that offers additional features like mass and offline revocation with minimal computing and storage overhead; the 2025 *Public Key Accumulators for Revocation of Non-Anonymous Credentials* (IACR 2025/549), which already allows a holder to keep the accumulated value hidden so presentations are unlinkable with respect to revocation-update messages and gives an analytical+experimental cost comparison we can benchmark against; and a 2025 multi-layer 6G scheme combining a cuckoo-filter pre-filter with a dynamic RSA accumulator and BBS+ for scalable revocation.
- **Mobile prover tooling with precedent:** Android Rapidsnark and SnarkJS/WASM (SmartphoneDemocracy; Hermes Seal) — meaning the phone-side benchmark is a known-good path, not a research gamble.

---

## Revised, defensible claims for the paper (replace the originals)

| Dimension | Indefensible original (from Gemini notes) | Defensible, grounded replacement |
|---|---|---|
| Mobile prover latency | "Sub-50 ms on mobile ARM" | **Sub-second proving, low-ms verification** on a real phone for a purpose-built BBS+/Groth16 circuit (SmartphoneDemocracy; VehiclePassport; FibRace) |
| Proving engine | Jolt/Lasso zkVM on phone | **Hand-built circuit** (Circom/gnark or Halo2); zkVM explicitly rejected with measured justification |
| Core novelty | "Mathematically bulletproof, enterprise-ready" lookup architecture | **Three-axis revocation-trilemma characterization** for healthcare provider auth, grounded in the negative-accumulator communication lower bound + documented freshness/untraceability tradeoffs |
| Freshness | "Eliminates the staleness window" (contradicted by 60 s broadcast) | **Epoch parameter ε made explicit**, with a bounded exposure window and an optional online positive-confirmation fast-path for high-risk actions |
| Setup assumption | Unstated | **Transparent (no trusted setup) variant reported** alongside Groth16 |
| Post-quantum | Implied "future-proof" | **Future-work, costed**: PQ-signature-in-circuit is millions of constraints (ZK-ACE) — stated, not hidden |
| Threat statistics | "$14.6 B" as fact | **Scale-of-threat framing** tied to impersonation-specific cases (1M+ stolen identities; AI fake-doctor pages) |

---

## References (self-contained)

**Formal foundations / the trilemma's pairwise results**
1. F. Baldimtsi, J. Camenisch, M. Dubovitskaya, A. Lysyanskaya, L. Reyzin, K. Samelin, S. Yakoubov. *Accumulators with Applications to Anonymity-Preserving Revocation.* IACR ePrint 2017/043; IEEE EuroS&P 2017, pp. 301–315. https://eprint.iacr.org/2017/043
2. F. Buccafurri, A. Licciardi. *Towards Privacy-Preserving Revocation of Verifiable Credentials with Time-Flexibility.* arXiv 2503.22010, 2025; IEEE 2025. https://arxiv.org/abs/2503.22010
3. *UPPR: Universal Privacy-Preserving Revocation.* IACR ePrint 2025/1919, 2025. https://eprint.iacr.org/2025/1919
4. P. Hölzl, M. Roland, R. Mayrhofer. *Disposable Dynamic Accumulators: toward practical privacy-preserving mobile eIDs with scalable revocation.* Int. J. Inf. Secur., Springer, 2019. https://link.springer.com/article/10.1007/s10207-019-00458-7

**Measured mobile / small-circuit benchmarks (replace vendor blogs)**
5. S. Malatrait, A. Sirac. *FibRace: a large-scale benchmark of client-side proving on mobile devices.* arXiv 2510.14693, 2025. https://arxiv.org/pdf/2510.14693
6. *SmartphoneDemocracy: Privacy-Preserving E-Voting on Decentralized Infrastructure using Novel European Identity* (BBS + Groth16 on mobile). arXiv 2507.09453, 2025. https://arxiv.org/pdf/2507.09453
7. *VehiclePassport: A GAIA-X-Aligned, Blockchain-Anchored Privacy-Preserving Zero-Knowledge Digital Passport for Smart Vehicles.* arXiv 2509.06133, 2025. https://arxiv.org/pdf/2509.06133
8. *Hermes Seal: Zero-Knowledge Assurance for Autonomous Vehicle Communications* (SnarkJS/WASM vs. Rapidsnark methodology). arXiv 2603.26343, 2026. https://arxiv.org/pdf/2603.26343
9. *Need for zkSpeed: Accelerating HyperPlonk for Zero-Knowledge Proofs* (Groth16 192-byte proofs; trusted-setup discussion). IACR ePrint 2025/620, 2025. https://eprint.iacr.org/2025/620.pdf

**Post-quantum cost reality / novelty sharpening**
10. *ZK-ACE: Identity-Centric Zero-Knowledge Authorization for Post-Quantum Blockchain Systems* (lattice-signature-in-circuit ≈ millions of constraints). arXiv 2603.07974, 2026. https://arxiv.org/pdf/2603.07974

**Accumulator building blocks for the PoC**
11. J. Camenisch, A. Lysyanskaya. *Dynamic Accumulators and Application to Efficient Revocation of Anonymous Credentials.* CRYPTO 2002. https://link.springer.com/chapter/10.1007/3-540-45708-9_5
12. *Public Key Accumulators for Revocation of Non-Anonymous Credentials* (hidden accumulated value → unlinkable; cost comparison). IACR ePrint 2025/549, 2025. https://eprint.iacr.org/2025/549.pdf
13. *EVOKE: efficient revocation of verifiable credentials in IoT networks* (ECC accumulator; offline + mass revocation). Referenced via https://www.researchgate.net/publication/221010775
14. *Efficient Multi-Layer Credential Revocation Scheme for 6G Using Dynamic RSA Accumulators and Blockchain* (cuckoo-filter pre-filter + RSA accumulator + BBS+). 2025. https://www.researchgate.net/publication/221354682

**Healthcare provider-vs-patient gap (motivation)**
15. *Ethical AI in Healthcare: Integrating Zero-Knowledge Proofs and Smart Contracts for Transparent Data Governance.* MDPI Bioengineering 12(11):1236, 2025 (patient/consent-centric; no hospital-scale pilot). https://www.mdpi.com/2306-5354/12/11/1236

*Note: items 13–14 are indexed via ResearchGate landing pages; cite the underlying venue (DOI) in the final paper. Vendor/VC benchmarks (a16z, Aztec, Fenbushi) from the main report should be retained only as labeled, non-peer-reviewed corroboration for the "why not a zkVM" argument.*


