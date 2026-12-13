# Capability matrix

| Capability | Status | Evidence |
|---|---|---|
| PQ signing in pinned postfiatd | UNSUPPORTED (absent) | inventory ml_dsa/slh_dsa hits 0; KeyType.h:28-31 |
| Artifact signing / checksum manifest in pinned tree | UNSUPPORTED (absent) | inventory verdicts NO |
| ML-DSA-44/65/87 sign+verify (liboqs 0.16.0) | SUPPORTED (measured) | benchmark.log round_trip 15/15 |
| SLH-DSA pure 12 sets sign+verify | SUPPORTED (measured) | benchmark.log; `s` sign medians 0.71-2.34 s |
| Hybrid AND-policy bundle accept | SUPPORTED (drill) | PASS hybrid_and_accept |
| Tampered artifact/manifest rejection | SUPPORTED (drill) | PASS tamper_artifact/manifest_rejected |
| Tampered/truncated signature, wrong key (x3 algs) | SUPPORTED (drill) | 9 PASS lines in drill.log |
| Downgrade rejection (classical-only/PQ-only/single-PQ) | SUPPORTED (drill policy) | 3 PASS downgrade_*_rejected |
| Rollback rejection / rotation accept | SUPPORTED (drill) | PASS rollback_rejected, rotation_accepted |
| Cross-machine timing reproducibility | UNTESTED | single machine; run1 vs run2 same host |
| Constant-time / side-channel resistance | UNTESTABLE here | no leakage measurement performed |
| HSM / offline root key custody | UNTESTED | drill keys in temp dir only |
| Standards conformance beyond liboqs naming | UNTESTABLE here | no KAT vectors run |
