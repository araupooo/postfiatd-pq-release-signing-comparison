# PQ release-signing comparison assessment

Pinned upstream: postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. Candidate library: liboqs 0.16.0
(commit `5a1a854b0dc9f2141bdc771c555ee60c37950183`, asserted in CI).
Classical component: Ed25519 via OpenSSL. All measurements are fresh
runs recorded unedited in `outputs/`; run 1 is full scale, run 2 is
scale 5 (iteration counts divided by 5, stated in the log header).
Timing is single-machine measurement only, not a side-channel claim.

## Delta versus prior release-signing work
Prior packs inventoried the absence of PQ signing and benchmarked
parameter sets. This pack adds an end-to-end release-artifact drill
(`scripts/drill.py`): dummy release artifacts -> canonical manifest
-> hybrid AND-policy bundle (Ed25519 + ML-DSA-65 +
SLH-DSA-SHAKE-128s, all must verify) -> 15 negative tests
(tampered artifact/manifest/signature, wrong key, truncated
signature, three downgrade shapes, rollback) plus rotation.
Result: `DRILL_SUMMARY pass=17 fail=0`, `DRILL: OK`
(`outputs/drill.log`).

## Size and timing (medians; ms unless marked us)

| Parameter set | pk B | sk B | sig B | sign median run1 | sign median run2 | verify median run1 | verify median run2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ML-DSA-44 | 1312 | 2560 | 2420 | 81.1us | 78.6us | 30.3us | 30.4us |
| ML-DSA-65 | 1952 | 4032 | 3309 | 125.6us | 123.6us | 48.0us | 48.3us |
| ML-DSA-87 | 2592 | 4896 | 4627 | 151.8us | 147.9us | 70.1us | 70.3us |
| SLH_DSA_PURE_SHA2_128S | 32 | 64 | 7856 | 726.782 | 711.526 | 826.0us | 724.2us |
| SLH_DSA_PURE_SHA2_128F | 32 | 64 | 17088 | 37.880 | 33.999 | 2.036 | 1.916 |
| SLH_DSA_PURE_SHA2_192S | 48 | 96 | 16224 | 1339.837 | 1286.476 | 1.370 | 1.044 |
| SLH_DSA_PURE_SHA2_192F | 48 | 96 | 35664 | 57.403 | 55.955 | 3.007 | 2.949 |
| SLH_DSA_PURE_SHA2_256S | 64 | 128 | 29792 | 1153.965 | 1153.338 | 1.526 | 1.559 |
| SLH_DSA_PURE_SHA2_256F | 64 | 128 | 49856 | 116.404 | 115.927 | 2.933 | 3.168 |
| SLH_DSA_PURE_SHAKE_128S | 32 | 64 | 7856 | 1297.693 | 1324.970 | 1.248 | 1.353 |
| SLH_DSA_PURE_SHAKE_128F | 32 | 64 | 17088 | 62.136 | 62.943 | 3.549 | 3.654 |
| SLH_DSA_PURE_SHAKE_192S | 48 | 96 | 16224 | 2307.593 | 2339.126 | 1.827 | 1.817 |
| SLH_DSA_PURE_SHAKE_192F | 48 | 96 | 35664 | 101.761 | 103.160 | 5.201 | 5.504 |
| SLH_DSA_PURE_SHAKE_256S | 64 | 128 | 29792 | 2050.444 | 2148.950 | 2.612 | 2.644 |
| SLH_DSA_PURE_SHAKE_256F | 64 | 128 | 49856 | 207.949 | 215.317 | 5.391 | 5.529 |

Full distributions (n, min, mean, median, p95, max) are in
`outputs/benchmark.log` and `outputs/benchmark-run2.log`. Every set:
`round_trip: OK`, `tamper_signature_rejected: OK`,
`tamper_message_rejected: OK` (15/15 sets, both runs),
`ALL_CHECKS: OK`.

## Recommendation matrix

| Use case | Recommendation | Basis (measured) |
|---|---|---|
| Online / per-release signing (CI signer) | Hybrid Ed25519 + ML-DSA-65 | ML-DSA-65 sign median 125.6us, verify 48.0us, sig 3309 B; drill AND-policy rejects classical-only downgrade |
| Offline root / long-lived anchor key | Hybrid Ed25519 + ML-DSA-65 + SLH-DSA-SHAKE-128s (128s only offline) | SLH-DSA-SHAKE-128s sign median 1297.693 (~10328x ML-DSA-65), sig 7856 B (~2.4x); hash-based diversity, small pk 32 B |
| Bandwidth-constrained distribution | ML-DSA-44 hybrid, accept lower category | sig 2420 B, sign median 81.1us |
| SLH-DSA `f` variants | Only where sign latency matters more than size | e.g. SHA2-128f sign 37.880 but sig 17088 B |
| SLH-DSA `s` variants online | Not recommended | sign medians 0.71-2.34 s across `s` sets (run 1) |

Security-category and standards mapping (FIPS 204/205) is stated as
library parameter naming only; no independent cryptanalysis was done
(claim C-16 UNTESTABLE).
