# Fresh-clone reproduction transcript

Method: pack copied to a clean directory (`/tmp/fresh-pack`, no
`.git`, no caches); commands below run there. Inventory reads a
postfiatd checkout at pinned commit
`0085a1ff885d6a446369cf73a4430f75af22be55`; CI performs the same
steps from a fresh depth-1 fetch of that commit and a fresh build
of liboqs 0.16.0 (commit asserted in `.github/workflows/ci.yml`).

```sh
cp -r <pack> /tmp/fresh-pack
cd /tmp/fresh-pack
python3 scripts/inventory.py <postfiatd-at-0085a1f> > /tmp/fresh-inventory.log; echo exit=$?
# exit=0
diff outputs/inventory.log /tmp/fresh-inventory.log; echo exit=$?
# exit=0  (byte-identical)
LIBOQS_DIR=<liboqs-0.16.0-install> python3 scripts/run_harness.py 1 drill; echo exit=$?
# exit=0
# DRILL_SUMMARY pass=17 fail=0
# DRILL: OK
python3 scripts/verify_digests.py; echo exit=$?
# exit=0  (all SHA256SUMS entries OK; manifest_primary_digest_match: YES)
sha256sum outputs/inventory.log outputs/benchmark.log outputs/benchmark-run2.log outputs/drill.log
```

SHA-256 of committed evidence outputs (full 64-char hex):

```
d4bd49bf74eae71f72f29bf238d6a230696c03e868c3dbad0d57b3aac31cb6f1  outputs/inventory.log
c43a86665c5eeb2fa2a1dab91ed229f276ff7fd453325e5c993aec1cd7c4ea09  outputs/benchmark.log
86c42f831cee61cb7fa0684a24b0c612e5e4a9ca84d1aeaa9594f8f734c3e201  outputs/benchmark-run2.log
8836231a162712666926b618fa553c43b6cc2d6270334d17f3b785bf38912995  outputs/drill.log
```

Primary digest definition: SHA-256 of the `SHA256SUMS` file itself,
recorded in `manifest.json` and printed by
`scripts/verify_digests.py`. It is deliberately not embedded in
this transcript, since this file is itself covered by `SHA256SUMS`.
Benchmark timing lines are machine-dependent; CI diffs verdicts and
sizes, not timings.
