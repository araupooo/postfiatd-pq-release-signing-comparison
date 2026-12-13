# PQ release-signing comparison evidence pack

Delta assessment of ML-DSA vs SLH-DSA and hybrid classical+PQ
release signing for postfiatd pinned at
`0085a1ff885d6a446369cf73a4430f75af22be55`, with an end-to-end release-artifact signing drill.

## Published links
- Repository: https://github.com/araupooo/postfiatd-pq-release-signing-comparison
- Assessment: https://raw.githubusercontent.com/araupooo/postfiatd-pq-release-signing-comparison/main/assessment.md
- Claim-evidence index: https://raw.githubusercontent.com/araupooo/postfiatd-pq-release-signing-comparison/main/claim-evidence-index.md
- Fresh-clone transcript: https://raw.githubusercontent.com/araupooo/postfiatd-pq-release-signing-comparison/main/fresh-clone-transcript.md
- SHA-256 manifest: https://raw.githubusercontent.com/araupooo/postfiatd-pq-release-signing-comparison/main/SHA256SUMS
- Clean-runner CI: https://github.com/araupooo/postfiatd-pq-release-signing-comparison/actions

## Scope and toolchain
Pinned upstream postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55` (inventory only; no PQ signing
exists in-tree). Candidate: liboqs 0.16.0 (commit
`5a1a854b0dc9f2141bdc771c555ee60c37950183`) + Ed25519 via OpenSSL.
Python 3.12 stdlib harness; C bench/drill tools compiled `-O3`.
Primary digest = SHA-256 of the `SHA256SUMS` file itself (full
64-char hex), recorded in `manifest.json` and printed by
`scripts/verify_digests.py`.

## Reproduce
```sh
python3 scripts/verify_digests.py
python3 scripts/inventory.py <postfiatd-checkout-at-pinned-commit>
LIBOQS_DIR=<liboqs-0.16.0-install> python3 scripts/run_harness.py 1 bench
LIBOQS_DIR=<liboqs-0.16.0-install> python3 scripts/run_harness.py 1 drill
```
Without liboqs the harness prints UNMEASURED and exits 2; it never
fabricates numbers. Timing lines are machine-dependent and are not
byte-diffed in CI; verdicts, sizes and digests are.

## Layout
`assessment.md` (recommendation matrix), `interface-inventory.md`,
`capability-matrix.md`, `findings.md`, `claim-evidence-index.md`,
`fresh-clone-transcript.md`, `scripts/` (inventory, bench, drill,
verify_digests), `outputs/` (unedited inventory/benchmark/drill
logs), `SHA256SUMS`, `manifest.json`, `.github/workflows/ci.yml`.
