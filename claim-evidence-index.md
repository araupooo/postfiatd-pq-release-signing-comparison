# Claim-evidence index

Labels: SOURCE = pinned source/inventory; HARNESS = measured output
in `outputs/`; ANALYSIS = recommendation derived from measured
rows; UNSUPPORTED/UNTESTABLE/UNTESTED = explicitly not claimed.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C-01 | No ML-DSA/SLH-DSA code in pinned tree | SOURCE | ml_dsa/slh_dsa hits 0, inventory.log |
| C-02 | No artifact-signing/checksum-manifest machinery | SOURCE | inventory verdicts NO |
| C-03 | KeyType only secp256k1/ed25519 | SOURCE | KeyType.h:28-31 anchor |
| C-04 | Measured pk/sk/sig sizes, 15 sets | HARNESS | sizes_bytes lines, benchmark.log |
| C-05 | ML-DSA sign/verify medians (run1+run2) | HARNESS | benchmark logs |
| C-06 | SLH-DSA s-set sign medians 0.71-2.34 s | HARNESS | benchmark.log |
| C-07 | Hybrid bundle carries 3 signatures, sizes in drill log | HARNESS | signature_* lines, drill.log |
| C-08 | ML-DSA sign p95/max tail spread | HARNESS | benchmark.log distributions |
| C-09 | AND-policy accepts valid hybrid bundle | HARNESS | PASS hybrid_and_accept |
| C-10 | Downgrade shapes rejected (3) | HARNESS | PASS downgrade_*_rejected |
| C-11 | Tamper artifact/manifest/signature rejected | HARNESS | PASS tamper_* (5 lines) |
| C-12 | Wrong-key and truncated-sig rejected x3 algs | HARNESS | PASS wrong_key_*/truncated_* (6) |
| C-13 | Rollback rejected, rotation accepted | HARNESS | PASS rollback_rejected/rotation_accepted |
| C-14 | Recommendation: ML-DSA-65 hybrid online, SLH-128s offline root | ANALYSIS | assessment.md matrix from C-04..C-06 |
| C-15 | Other postfiatd commits / postfiatl1v2 branches | UNSUPPORTED | only pinned commit inventoried |
| C-16 | FIPS 204/205 conformance beyond liboqs naming | UNTESTABLE | no KAT vectors run |
| C-17 | Constant-time / side-channel resistance | UNTESTABLE | no leakage measurement |
| C-18 | HSM custody, production key ceremony | UNTESTED | temp-dir drill keys only |
