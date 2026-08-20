# Source papers

The PDFs themselves are not in this repository. They belong to their authors and
publishers, and a public mirror of them is not ours to provide. What is recorded
here is which works the deck and the figure corpus were built from, so that the
set can be reconstructed.

Most of these are open-access preprints and author-hosted drafts. Search the
title, or point `scripts/slidi_harvest.py` at it:

```bash
python3 scripts/slidi_harvest.py "Pairings for Beginners Costello" --out sources/papers
```

Every fetch made through the harvester is appended to `ledger/downloads.jsonl`
with its URL, byte count and SHA-256, so provenance for anything acquired that
way is exact. The files listed below predate the ledger and were collected by
hand; their filenames are the only record.

## Books and long-form notes

| File | Work |
|---|---|
| `boneh-shoup-applied-crypto.pdf` | Boneh and Shoup, *A Graduate Course in Applied Cryptography* |
| `thaler-proofs-args-zk.pdf` | Thaler, *Proofs, Arguments, and Zero-Knowledge* |
| `costello-pairings-for-beginners.pdf` | Costello, *Pairings for Beginners* |

## Signatures and anonymous credentials

| File |
|---|
| `anon-attestation-sdh-revisited.pdf` |
| `anon-self-credentials.pdf` |
| `anonymous-credentials-survey.pdf` |
| `au-susilo-mu-ktaa.pdf` |
| `bbs-sharp-eidas-2025-619.pdf` |
| `bbs-signature-scheme-analysis.pdf` |
| `boneh-boyen-sdh.pdf` |
| `epid-brickell-li.pdf` |
| `kvac-partial-disclosure.pdf` |
| `revisiting-bbs-tessaro-zhu.pdf` |
| `revisiting-kvac.pdf` |
| `server-aided-anon-creds.pdf` |
| `traceable-anon-creds-2025-126.pdf` |

## Threshold issuance and verifiable encryption

| File |
|---|
| `camenisch-shoup-venc.pdf` |
| `noninteractive-threshold-bbs.pdf` |
| `threshold-bbs-plus-2023-602.pdf` |

## Proof systems

| File |
|---|
| `bulletproofs.pdf` |
| `efficient-zk-arguments.pdf` |
| `groth16.pdf` |
| `legosnark-2019-142.pdf` |
| `stark.pdf` |

## Curves and pairings

| File |
|---|
| `efficient-pairings-survey.pdf` |
| `pairing-friendly-curves.pdf` |

## Identity, health and deployment

| File |
|---|
| `data-minimization-wallets.pdf` |
| `health-zkidm-sensors-2022.pdf` |
| `linkdid.pdf` |
| `papr-2023-137.pdf` |
| `ssi-survey.pdf` |
| `uppr-2025-1919.pdf` |
| `zkp-blockchain-survey.pdf` |
