#!/usr/bin/env python3
"""Verify SHA256SUMS (full 64-hex SHA-256) at the pack root.
Usage: verify_digests.py [pack-root]  (default: parent of scripts/)
SPDX-License-Identifier: MIT
"""
import hashlib, json, os, sys

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))
    sums = os.path.join(root, "SHA256SUMS")
    ok = bad = 0
    for line in open(sums):
        line = line.rstrip("\n")
        if not line:
            continue
        digest, rel = line.split("  ", 1)
        assert len(digest) == 64, f"truncated digest for {rel}"
        h = hashlib.sha256()
        with open(os.path.join(root, rel), "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        if h.hexdigest() == digest:
            ok += 1
        else:
            bad += 1
            print("MISMATCH:", rel, "expected", digest, "got", h.hexdigest())
    primary = hashlib.sha256(open(sums, "rb").read()).hexdigest()
    print("primary_digest sha256(SHA256SUMS):", primary)
    mpath = os.path.join(root, "manifest.json")
    if os.path.isfile(mpath):
        m = json.load(open(mpath))
        match = m.get("primary_digest") == primary
        print("manifest_primary_digest_match:", "YES" if match else "NO")
        if not match:
            bad += 1
    print(f"digests_ok: {ok} digests_bad: {bad}")
    print("DIGESTS: OK" if bad == 0 and ok > 0 else "DIGESTS: FAIL")
    return 0 if bad == 0 and ok > 0 else 1

if __name__ == "__main__":
    sys.exit(main())
