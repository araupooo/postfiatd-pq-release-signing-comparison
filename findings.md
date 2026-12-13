# Findings (severity-ranked)

## F-01 (HIGH) — No PQ or artifact signing exists in the pinned tree
ml_dsa/slh_dsa/artifact-signing/checksum-manifest term hits are all
0; `KeyType` is secp256k1/ed25519 only (KeyType.h:28-31). Release
integrity currently rests on registry/workflow controls (docker
login/push anchors, build.yml:81/87/92), not signed artifacts.
Claims C-01, C-02.

## F-02 (MEDIUM) — Downgrade is the critical hybrid failure mode
A verifier accepting any subset silently loses PQ protection. The
drill AND-policy rejects classical-only, PQ-only and single-PQ
bundles (3 PASS), but that policy exists only in this pack's drill,
not in postfiatd. Claims C-09, C-10.

## F-03 (MEDIUM) — SLH-DSA `s` signing latency blocks online use
`s` sign medians 0.71-2.34 s vs ML-DSA-65 125.6us
(~10328x for SHAKE-128s). Suitable only for offline root
signing. Claims C-05, C-06.

## F-04 (LOW) — Signature size dominates distribution cost
SLH-DSA sigs 7,856-49,856 B vs ML-DSA 2,420-4,627 B; hybrid bundle
in the drill carries all three signatures. Claims C-04, C-07.

## F-05 (LOW) — Timing tails are wide for ML-DSA signing
Median vs p95/max spread in benchmark.log (rejection sampling);
capacity planning must use p95, not median. Claim C-08.
