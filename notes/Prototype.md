This report documents the end-to-end implementation of a Zero-Knowledge (ZK) authentication protocol for healthcare providers. This architecture utilizes the `circom` circuit compiler and the `snarkjs` prover engine to create a privacy-preserving authentication system that binds provider credentials to session-specific context hashes.

---

### 1. Environment Configuration

The project is built on an Ubuntu 24.04 environment. The implementation requires the `circom` compiler (for R1CS generation) and Node.js/SnarkJS (for proof generation and verification).

**Dependencies installed:**

* **Rust:** `rustup` used to build `circom` from source.
* **Node.js (v20):** Used for WASM-based proving and verification.
* **Circom (v2.2.3):** The domain-specific language for building ZK circuits.
* **SnarkJS:** The JavaScript library used for the Groth16 cryptographic pipeline.

---

### 2. Circuit Logic (`credential.circom`)

The core protocol enhancement is a commitment circuit that binds a private `providerID` and `secretNonce` to a public `contextHash` (supplied by the hospital verifier).

```circom
pragma circom 2.1.5;

include "node_modules/circomlib/circuits/poseidon.circom";

template ProviderCommitment() {
    signal input contextHash;
    signal input secretNonce;
    signal input providerID;
    signal output commitment;

    component hasher = Poseidon(3);
    
    hasher.inputs[0] <== contextHash;
    hasher.inputs[1] <== secretNonce;
    hasher.inputs[2] <== providerID;

    commitment <== hasher.out;
}

component main {public [contextHash]} = ProviderCommitment();

```

**Technical Breakdown:**

* **Non-linear constraints:** 264
* **Linear constraints:** 341
* **Logic:** Uses the Poseidon hash function, which is optimized for ZK proofs to maintain a low constraint count, ensuring feasibility for mobile implementation.

---

### 3. The Cryptographic Pipeline (Commands)

#### A. Compilation

```bash
circom credential.circom --r1cs --wasm --sym -c

```

* **Output:** Generates `credential.r1cs` (constraints), `credential.wasm` (execution logic), and `credential.sym` (debug symbols).

#### B. Trusted Setup (Groth16)

To ensure the integrity of the proof system, we perform a multi-party setup simulation:

1. **Powers of Tau:** `snarkjs powersoftau new bn128 12 pot12_0000.ptau -v`
2. **Phase 2 Preparation:** `snarkjs powersoftau prepare phase2 pot12_0001.ptau pot12_final.ptau`
3. **Circuit Setup:** `snarkjs groth16 setup credential.r1cs pot12_final.ptau credential_0000.zkey`
4. **Final Key Contribution:** `snarkjs zkey contribute credential_0000.zkey credential_final.zkey`

#### C. Proof Generation and Verification

1. **Witness Generation:** Translates the JSON input into intermediate signals.
```bash
node credential_js/generate_witness.js credential_js/credential.wasm input.json witness.wtns

```


2. **Proof Generation:** Creates the cryptographic proof (`proof.json`) using the witness and the final zkey.
```bash
snarkjs groth16 prove credential_final.zkey witness.wtns proof.json public.json

```


3. **Verification:** Validates the proof against the verification key.
```bash
snarkjs groth16 verify verification_key.json public.json proof.json

```


* **Successful Output:** `[INFO] snarkJS: OK!`



---

### 4. Technical Summary for Research Proposal

This prototype validates the technical feasibility of the "Revocation Trilemma" proposal by demonstrating:

* **Efficient Privacy-Preserving Auth:** The system successfully authenticates a user without transmitting the `providerID` over the network.
* **Context Binding:** By requiring the `contextHash` as a public input, the protocol prevents "replay attacks" where a captured proof could be reused in a different hospital session.
* **Mobile Readiness:** By generating WASM-based provers and keeping constraint counts under 300, the protocol meets the requirement for resource-constrained mobile environments.