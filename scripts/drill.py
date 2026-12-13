#!/usr/bin/env python3
"""End-to-end release-artifact hybrid signing drill.

Bundle policy (AND): a release manifest is accepted only if ALL of
Ed25519 (OpenSSL), ML-DSA-65 and SLH-DSA-SHAKE-128s (liboqs via
release_sign) signatures verify over the canonical manifest AND every
artifact digest in the manifest matches the artifact bytes AND the
manifest sequence is not a rollback. Any missing signature class is
a downgrade and is rejected before verification.

Negative tests: tampered artifact, tampered manifest, tampered
signature byte (per algorithm), wrong key (per algorithm),
truncated signature (per algorithm), classical-only downgrade,
PQ-only downgrade, single-PQ downgrade, rollback. Secret keys live
only in a temporary directory, deleted on exit. Full SHA-256
digests printed. Usage: drill.py <path-to-release_sign>
SPDX-License-Identifier: MIT
"""
import hashlib, json, os, subprocess, sys, tempfile

ML = "ML-DSA-65"
SLH = "SLH_DSA_PURE_SHAKE_128S"
PASS = FAIL = 0

def sha(b):
    return hashlib.sha256(b).hexdigest()

def check(name, ok):
    global PASS, FAIL
    print(("PASS " if ok else "FAIL ") + name)
    if ok:
        PASS += 1
    else:
        FAIL += 1

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("$", " ".join(os.path.basename(c) if "/" in c else c
                        for c in cmd), "-> exit", r.returncode)
    if r.stdout.strip():
        print(r.stdout.strip())
    return r

def canonical(m):
    return json.dumps(m, sort_keys=True, separators=(",", ":")).encode()

def main():
    tool = sys.argv[1]
    with tempfile.TemporaryDirectory() as td:
        def p(n):
            return os.path.join(td, n)
        artifacts = {
            "postfiatd-linux-x86_64.tar.gz": b"dummy-release-binary-v1\n" * 4096,
            "postfiatd-linux-arm64.tar.gz": b"dummy-release-binary-arm\n" * 4096,
            "SHA256SUMS.release": b"dummy-checksum-file\n" * 64,
        }
        for name, data in artifacts.items():
            open(p(name), "wb").write(data)
            print(f"artifact {name} bytes={len(data)} sha256={sha(data)}")
        # Two hybrid key sets: A = signer, B = wrong-key / rotation.
        for tag in ("A", "B"):
            run(["openssl", "genpkey", "-algorithm", "ed25519",
                 "-out", p(f"ed{tag}.sk")])
            run(["openssl", "pkey", "-in", p(f"ed{tag}.sk"),
                 "-pubout", "-out", p(f"ed{tag}.pk")])
            run([tool, "keygen", ML, p(f"ml{tag}.pk"), p(f"ml{tag}.sk")])
            run([tool, "keygen", SLH, p(f"slh{tag}.pk"), p(f"slh{tag}.sk")])
            for kind in ("ed", "ml", "slh"):
                print(f"key_{tag}_{kind}_pk_sha256:",
                      sha(open(p(f"{kind}{tag}.pk"), "rb").read()))

        def manifest(seq):
            return {"release": "0.0.0-drill", "sequence": seq,
                    "artifacts": {n: sha(d) for n, d in artifacts.items()}}

        def sign_all(m, tag="A"):
            msg = canonical(m)
            open(p("manifest.json"), "wb").write(msg)
            print("manifest_sha256:", sha(msg))
            sigs = {}
            r = run(["openssl", "pkeyutl", "-sign", "-inkey",
                     p(f"ed{tag}.sk"), "-rawin", "-in", p("manifest.json"),
                     "-out", p("sig.ed")])
            sigs["ed"] = open(p("sig.ed"), "rb").read() if r.returncode == 0 else b""
            for kind, alg in (("ml", ML), ("slh", SLH)):
                run([tool, "sign", alg, p(f"{kind}{tag}.sk"),
                     p("manifest.json"), p(f"sig.{kind}")])
                sigs[kind] = open(p(f"sig.{kind}"), "rb").read()
            for kind, s in sigs.items():
                print(f"signature_{kind} bytes={len(s)} sha256={sha(s)}")
            return sigs

        def verify_one(kind, msg_bytes, sig, tag="A"):
            open(p("vmsg"), "wb").write(msg_bytes)
            open(p("vsig"), "wb").write(sig)
            if kind == "ed":
                r = run(["openssl", "pkeyutl", "-verify", "-pubin",
                         "-inkey", p(f"ed{tag}.pk"), "-rawin",
                         "-in", p("vmsg"), "-sigfile", p("vsig")])
            else:
                alg = ML if kind == "ml" else SLH
                r = run([tool, "verify", alg, p(f"{kind}{tag}.pk"),
                         p("vmsg"), p("vsig")])
            return r.returncode == 0

        def accept(m, sigs, arts, min_seq, tag="A"):
            """AND-policy bundle verification. Returns (ok, reason)."""
            for kind in ("ed", "ml", "slh"):
                if not sigs.get(kind):
                    return False, f"downgrade_missing_{kind}"
            if m["sequence"] < min_seq:
                return False, "rollback"
            for name, digest in m["artifacts"].items():
                if name not in arts or sha(arts[name]) != digest:
                    return False, f"artifact_digest_mismatch_{name}"
            msg = canonical(m)
            for kind in ("ed", "ml", "slh"):
                if not verify_one(kind, msg, sigs[kind], tag):
                    return False, f"signature_invalid_{kind}"
            return True, "ok"

        m = manifest(2)
        sigs = sign_all(m)
        ok, why = accept(m, sigs, artifacts, 2)
        print("bundle_accept:", ok, why)
        check("hybrid_and_accept", ok)

        bad = dict(artifacts)
        bad["postfiatd-linux-x86_64.tar.gz"] = artifacts[
            "postfiatd-linux-x86_64.tar.gz"] + b"x"
        ok, why = accept(m, sigs, bad, 2)
        print("tamper_artifact:", ok, why)
        check("tamper_artifact_rejected", not ok)

        m_bad = manifest(2)
        m_bad["release"] = "0.0.0-evil"
        ok, why = accept(m_bad, sigs, artifacts, 2)
        print("tamper_manifest:", ok, why)
        check("tamper_manifest_rejected", not ok)

        for kind in ("ed", "ml", "slh"):
            s = bytearray(sigs[kind]); s[len(s) // 2] ^= 1
            okv = verify_one(kind, canonical(m), bytes(s))
            print(f"tamper_signature_{kind}: verify={okv}")
            check(f"tamper_signature_{kind}_rejected", not okv)
        for kind in ("ed", "ml", "slh"):
            okv = verify_one(kind, canonical(m), sigs[kind], tag="B")
            print(f"wrong_key_{kind}: verify={okv}")
            check(f"wrong_key_{kind}_rejected", not okv)
        for kind in ("ed", "ml", "slh"):
            okv = verify_one(kind, canonical(m), sigs[kind][:-1])
            print(f"truncated_signature_{kind}: verify={okv}")
            check(f"truncated_signature_{kind}_rejected", not okv)

        for name, subset in (
                ("downgrade_classical_only", {"ed": sigs["ed"]}),
                ("downgrade_pq_only", {"ml": sigs["ml"], "slh": sigs["slh"]}),
                ("downgrade_single_pq", {"ed": sigs["ed"], "ml": sigs["ml"]})):
            ok, why = accept(m, subset, artifacts, 2)
            print(name + ":", ok, why)
            check(name + "_rejected", not ok)

        m_old = manifest(1)
        sigs_old = sign_all(m_old)
        ok, why = accept(m_old, sigs_old, artifacts, 2)
        print("rollback:", ok, why)
        check("rollback_rejected", not ok)

        sigs_b = sign_all(m, tag="B")
        ok, why = accept(m, sigs_b, artifacts, 2, tag="B")
        print("rotation_accept:", ok, why)
        check("rotation_accepted", ok)

    print(f"DRILL_SUMMARY pass={PASS} fail={FAIL}")
    print("DRILL: OK" if FAIL == 0 else "DRILL: FAIL")
    return 0 if FAIL == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
