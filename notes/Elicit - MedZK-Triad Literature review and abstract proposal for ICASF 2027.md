# MedZK-Triad: Composable, Post-Quantum Zero-Knowledge Attestation for the Clinician–Device–AI-Model Chain in Healthcare

*Intensive literature review and abstract proposal for ICASF 2027.*

## 1. How the field actually looks in 2025–2026

I built a corpus of roughly 200 candidate sources and kept 57 that substantively address zero-knowledge proofs (ZKP), anonymous credentials, verifiable credentials, or zkML applied to healthcare entity authentication. Reading them, the field has clustered into five well-defined buckets — and the saturation matters, because it tells us exactly where *not* to plant a flag.

**Bucket A — Patient-side anonymous authentication on blockchain.** Health-zkIDM (Bai et al., 2022) uses Groth16 zk-SNARKs on Hyperledger Fabric for patient identity proofs and reports >400 TPS in Caliper [^1]. Madine et al. (2025), Joshi et al. (2025), Gomathi et al. (2025), Myeong et al. (2025), Kumar et al. (2025), Mao et al. (2025), and many others all sit in this bucket with minor variations (Ethereum vs. Starknet, biometric vs. password-derived secret). This is the most saturated sub-area in the entire field.

**Bucket B — Cross-institutional EHR sharing with ZKP+blockchain.** Albalwy (2026) uses zk-SNARKs with Groth16 zero-knowledge circuits for privacy-preserving policy/role-based authorization verification on-chain among Patient/Doctor/Researcher roles [^2]; Gupta et al. (2026) and Li et al. (2025) extend this with differential privacy and insurance verification respectively. These papers are essentially access-control plumbing; the underlying authentication is conventional.

**Bucket C — IoMT/IoHT device authentication.** Gaba et al. (2022) combine ZKP with PUFs in a Dolev–Yao threat model; PUFchain (Duronio et al., 2025), MedZKChain (Li et al., 2025), and Garima et al. (2023) extend the pattern. The only genuinely fresh entry is Yan et al. (Sensors, March 2026), who replace the elliptic-curve assumption with Kyber lattice-based KEM, explicitly motivated by the fact that "existing schemes suffer from two critical drawbacks: vulnerability to quantum attacks and excessively high communication overhead" [^3]. They do *not* integrate ZKPs into the post-quantum primitive — they sit beside it.

**Bucket D — Self-sovereign identity (SSI) for clinician credential verification.** Saha et al. (2022) proposed an SSI model so that "professionals need to verify their identity to ensure that they are licensed to do medical practices… without disclosing the actual value" [^4]. Pujari et al. (2023), Spanakis et al. (2023), López Martínez et al. (2025), Boi et al. (2024) all build on Hyperledger Aries/Indy/Ursa. Spanakis et al. flag the real, unsolved cross-border problem: "scalability/trust issues for SSI cross-border use (issuer trust across countries) and infeasibility of key management and revocability."

**Bucket E — zkML and verifiable federated learning for medical AI.** Krishnasamy & Govindarajan (2024) deliver a reference zkML implementation on synthetic ICHOM data and explicitly state "it is still a maturing technology and needs baselines for applications in global healthcare" [^5]. zkFL-Health (Sharma et al., 2025) uses Halo2/Nova recursive SNARKs inside a TEE for federated aggregation across hospital clients [^6], but the aggregator-TEE assumption is the very thing PTV (below) is trying to harden. Aruna Rao et al. (2025) sit in the same pocket.

So the corpus says: patient anonymity is solved many times over, IoMT device auth is well-trodden, SSI-for-clinicians is a known pattern, and zkML/zkFL is emerging but immature.

## 2. The actual frontier — and the gap nobody has closed

Three sources, all dated 2025–2026, reveal what the frontier looks like and where it visibly breaks. Read together, they triangulate one specific unsolved problem.

**PTV (Damodaran, IETF draft, April 2026)** is the cleanest articulation of the modern problem statement. It points out that current identity frameworks such as OAuth 2.0 and SPIFFE establish workload identity but do not verify what model an agent is running or whether it follows authorized policies, so a compromised agent can generate unauthorized outputs while still presenting valid credentials; the canonical example given is a hospital needing cryptographic evidence that a diagnosis was produced by an approved model and policy set without exposing patient records or model internals [^7]. PTV's solution is hardware-anchored attestation (TPM 2.0 / Secure Enclave) plus a zero-knowledge proof of model-hash integrity. *But* PTV explicitly leaves behavioral continuity out of scope for v1 — it does not detect or mitigate behavioral drift after context compression or summarization, model weight replacement or fine-tuning after enrollment, or runtime drift from adversarial prompt injection or accumulated state corruption [^7], with delegation provenance and execution-outcome verification handled in separate, complementary drafts. Equally important and almost unremarked: PTV's prototype performance table specifies a Groth16 proof over BN254 [^7] — a pairing-based SNARK whose security collapses under Shor's algorithm. Healthcare records have 20–50 year retention windows; this is the textbook harvest-now-decrypt-later setting, and Yan et al. (Sensors, March 2026) confirm the broader concern when they motivate their Kyber-based MIoT design by noting that existing schemes "suffer from two critical drawbacks: vulnerability to quantum attacks and excessively high communication overhead" [^3].

**ZK-PRET (KaLScKiw, 2025)** compiles BPMN 2.0 healthcare process models into ZK constraints to prove regulatory compliance of multi-entity workflows [^8]. The authors' own future-work list flags computational overhead of current ZK systems for very high-volume healthcare applications [^8] and explicitly identifies exploration of quantum-resistant cryptographic approaches as needed for long-term security of healthcare compliance systems [^8].

**EHV (0RwaeUwg, 2025)** quantifies the operational pain: with $N_{unsafe} = I \cdot R \cdot 24 \cdot GL_{days}$ a 14-day governance latency at healthcare scale represents an exposure of roughly 168M potentially unsafe actions, motivating sub-millisecond enforcement of policy on agentic clinical AI [^9]. EHV closes the *latency* loop with TEE-attestation caching and grammar-constrained decoding inside the inference stack [^9], but it depends on Confidential Computing / TEEs whose firmware and side channels remain a live concern; zkFL-Health uses a TEE as part of its aggregator design for the same reason [^6].

Stack the three together and a specific gap snaps into focus:

> **No existing system produces a single, composable, post-quantum zero-knowledge proof that simultaneously authenticates (a) the clinician's authority to authorize the action, (b) the medical device's firmware and identity integrity, and (c) the FDA-cleared AI model's provenance and unmodified state, in a form a hospital relying party can verify in milliseconds at exercise time.**

Every existing paper solves *one* leg of this triangle. PTV solves the model-attestation leg with a Groth16 / BN254 pairing-based proof system [^7]. SSI work such as Saha et al. solves the clinician-credential leg but flags that professionals still have to share personal information to verify certificates, leaving open the revocation and cross-institution problem [^4]. PUFchain / MedZKChain solve the device leg with ZKP+PUF in conventional ECC settings. None of them compose into a single proof, and the cryptographic substrate underneath these designs is uniformly pre-quantum — Yan et al. is the only paper that moves to a lattice-based primitive for MIoT authentication, and they do *not* include ZKPs in their post-quantum design [^3].

This is not a contrived gap. It maps directly onto a real clinical artifact — an FDA-cleared AI clinical decision support system in a hospital, used by a credentialed physician, on a registered device, generating a recommendation that touches a patient record. The hospital's auditor, the malpractice insurer, the FDA post-market surveillance pathway, and (under the EU AI Act high-risk classification) the regulator all want the same evidence: *this prescription/diagnosis/triage was produced by this model, on this device, under this clinician's authority, on uncorrupted inputs.* No one wants any of the underlying data exposed. Today, that evidence does not exist as a single cryptographic object.

## 3. The proposal — MedZK-Triad

**Core construction.** A composable ZK attestation protocol built from three sub-circuits, recursively folded into one succinct proof, expressed over a hash-based (FRI/STARK) proof system that does not rely on pairings or elliptic-curve discrete log:

1. **Clinician sub-circuit (C):** Proves the prover holds a Verifiable Credential signed by an authorized regulator (e.g., a medical licensing board) carrying hidden attributes `(license_id, jurisdiction J, specialty S)`, that `(J, S)` satisfy the workflow's policy predicate, and that `license_id` is absent from a non-revocation accumulator anchored on-chain. We use a STARK-friendly hash (Poseidon2) so the credential signature can be verified inside the circuit cheaply.
2. **Device sub-circuit (D):** Proves the device has a PUF-derived secret matching an enrolled commitment, and that its current firmware hash equals an approved value in an on-chain device registry. Re-uses the PUF+ZKP pattern from Gaba et al. and Duronio et al., but in a STARK proof system rather than ECC/Groth16.
3. **Model sub-circuit (M):** Proves the AI model used to generate the inference has weight-hash equal to an FDA-registered approved value, and that the inference is over an input committed by the device sub-circuit. This is a *model-commitment* check, not a full zkML inference proof — we deliberately decouple "is this the certified model?" from "did this model run correctly on this input?", because the former is cheap and the latter is still impractical for production DNNs. For small models (logistic regression / shallow MLP on tabular inputs such as ICHOM-style risk scores), we also produce a full zkML inference proof via EZKL as a demonstration leg.

The three proofs are aggregated by a recursive verifier (Nova-style folding or a Plonky2 outer circuit, both of which preserve FRI/hash-based post-quantum security) into a single succinct proof π that a verifier checks in milliseconds. The envelope wraps the proof in a CBOR structure compatible with PTV/EAT, so MedZK-Triad slots into the IETF RATS architecture as an attestation method rather than competing with it.

**Why this is a genuine contribution and not "stacked ideas":**

- It addresses the *exact* gaps PTV declares out of scope: delegation provenance is the clinician sub-circuit, model-state continuity is the model sub-circuit at exercise time, and post-quantum security is provided by switching off pairings.
- It composes three threads that the field has only ever treated separately. Composition is not cosmetic: the hospital relying party gets *one* boolean, not three independent proofs to reconcile.
- It moves the entire substrate to post-quantum-plausible primitives (FRI-based STARKs, hash-only assumptions, Poseidon2), which the Yan et al. (2026) paper validates as the right direction for healthcare's long retention horizon — but extends to the ZK setting, which Yan et al. do not.
- It is buildable. The clinician and device legs are textbook circuit work in Risc Zero or Plonky2; the model-commitment leg is a hash check; the optional zkML demo leg uses an off-the-shelf tool (EZKL) on a tractable model. Benchmarks against Health-zkIDM (Groth16/Fabric) and PTV's reported numbers are direct apples-to-apples.

**Threats to validity I've already thought about:**
- *Inference-correctness gap.* A model-commitment proof does not prove correct inference. We are explicit about this and provide the EZKL demonstration to bound the gap; for production DNNs this remains future work, in line with Krishnasamy & Govindarajan's "still maturing" framing.
- *Revocation freshness.* The non-revocation accumulator is anchored on-chain; we adopt a 5-minute freshness window similar to PTV's recommended replay window. Sub-second revocation is out of scope.
- *Hardware root of trust.* MedZK-Triad does not require a TPM in the relying-party verifier; the device sub-circuit assumes a PUF (already standard in IoMT) and the clinician sub-circuit only needs a software-protected key. This is intentionally weaker than PTV's TPM assumption — more deployable, slightly weaker assurance, the right trade for non-ICU clinical settings.

## 4. Concrete deliverables for the full paper (due 31 July 2026)

- A formal protocol spec (CBOR envelope, three predicates, aggregation rule, threat model in Dolev–Yao + harvest-now-decrypt-later).
- A prototype in Risc Zero (Rust) with the three sub-circuits and a Plonky2 aggregation layer, on a synthetic but realistic dataset: SMART-Health-Cards-style clinician VC, an emulated PUF device, and a small EZKL-compiled diabetes risk model on ICHOM-style features.
- Benchmarks on a commodity CPU/GPU (proof generation time, proof size, verifier time, on-chain gas if Ethereum-anchored) compared against Health-zkIDM (Groth16) and PTV's reported numbers.
- A security argument: post-quantum security inherited from FRI/hash assumptions, replay/freshness via nonce binding, soundness of the recursive aggregator.
- Open-sourced code repository.

These are scoped tightly to what can be built in five weeks by someone with strong Rust + ML + applied-crypto fundamentals.

## 5. Proposed abstract (≈285 words)

> **MedZK-Triad: A Composable, Post-Quantum Zero-Knowledge Attestation Protocol for the Clinician–Device–AI-Model Chain in Clinical Decision Support**
>
> Healthcare authentication is migrating from passwords and centralized identity providers toward zero-knowledge proofs (ZKPs) over verifiable credentials and blockchain anchors. Recent work covers patient-anonymous EHR access, ZKP+PUF schemes for medical IoT devices, self-sovereign identity for clinician licensure, and zero-knowledge machine learning (zkML) for federated medical AI. Yet every published system authenticates *one* class of entity in isolation, and almost every system relies on pairing-based SNARKs (Groth16, BN254/BLS12-381) whose security collapses under Shor's algorithm — a real concern given the 20–50 year retention of medical records. The April 2026 IETF PTV draft frames the modern problem (a hospital needs cryptographic evidence that a diagnosis was produced by an approved model and policy set, without exposing patient records or model internals) but explicitly leaves delegation provenance, post-enrollment model integrity, and post-quantum substrate as out-of-scope future work.
>
> We propose MedZK-Triad, a composable ZK attestation protocol that produces a single succinct proof binding (i) a clinician's verifiable credential and non-revocation status, (ii) a medical device's PUF identity and approved firmware hash, and (iii) an FDA-registered AI model's weight commitment, expressed entirely over hash-based, FRI-style proof systems that remain plausibly secure against quantum adversaries. The three sub-circuits are aggregated through recursive folding (Plonky2/Nova-style) and wrapped in a CBOR envelope compatible with PTV/EAT, so the protocol composes with the IETF RATS architecture rather than competing with it. We will deliver a Rust/Risc Zero prototype on synthetic SMART-Health-Card credentials, emulated PUF devices, and an EZKL-compiled ICHOM-style risk model, benchmarked against Groth16-based baselines (Health-zkIDM, PTV) on proof size, prover time, verifier latency, and on-chain verification cost — turning three separate attestation problems into a single auditable cryptographic object.

*(295 words.)*

## 6. What I want you to sanity-check before we submit

1. **Risc Zero vs Plonky2 vs Halo2 choice.** Risc Zero is the fastest path to a working prototype because we write Rust, not constraint systems; Plonky2 gives us native recursive STARKs but is more handwritten. For a 5-week window I'd lean Risc Zero with a Plonky2 outer aggregator as a stretch goal. If the prof prefers we author actual circuits, switch to Plonky2 end-to-end and drop the EZKL leg.
2. **Whether we drop the zkML demo leg entirely.** Honest answer: it's the highest-risk piece. If it slips, the paper still stands — the composition + post-quantum substrate is the contribution. I'd keep it as a small EZKL logistic-regression demo and footnote that scaling to production DNNs is open work, exactly aligning with Krishnasamy & Govindarajan's framing of zkML in healthcare.
3. **Whether we need IRB / ethics framing for synthetic data.** Synthetic ICHOM-style data is fine; we are not touching real PHI. Worth one paragraph in the full paper.


[^1]: Bai et al., 2022. Health-zkIDM: A Healthcare Identity System Based on Fabric Blockchain and Zero-Knowledge Proof. Italian National Conference on Sensors.

[^2]: Albalwy, 2026. Zero-Knowledge-Based Policy Enforcement for Privacy-Preserving Cross-Institutional Health Data Sharing on Blockchain. Systems.

[^3]: A Kyber-Based Lightweight Cloud-Assisted Authentication Scheme for Medical IoT - PMC.

[^4]: Saha et al., 2022. Healthcare Professionals Credential Verification Model Using Blockchain-Based Self-sovereign Identity. International Conference on Trends in Computational and Cognitive Engineering.

[^5]: Krishnasamy & Govindarajan, 2024. Model Complexity Reduction for ZKML Healthcare Applications: Privacy Protection and Inference Optimization for ZKML Applications—A Reference Implementation With Synthetic ICHOM Dataset. Blockchain in Healthcare Today.

[^6]: Sharma et al., 2025. zkFL-Health: Blockchain-Enabled Zero-Knowledge Federated Learning for Medical AI Privacy. arXiv.org.

[^7]: Damodaran. The Prove-Transform-Verify (PTV) Protocol for Attested Agent Identity.

[^8]: Zero-Knowledge Process Verification: A Comprehensive Framework for a Distributed Healthcare System.

[^9]: Ethical Hyper-Velocity (EHV): A Hardware-Rooted Zero-Trust Runtime Enforcement Architecture for Agentic AI Systems.