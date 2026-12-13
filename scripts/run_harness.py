#!/usr/bin/env python3
"""Compile and run bench_release_sig.c + drill.py against liboqs.
Usage: run_harness.py [scale] [bench|drill|all]
liboqs location: $LIBOQS_DIR (include/ + lib/liboqs.{a,so}), else
$LIBOQS_BUILD, else ./vendor/liboqs/build relative to this script.
Without it, prints UNMEASURED and exits 2; never fabricates numbers.
Stdlib only. SPDX-License-Identifier: MIT
"""
import os, platform, resource, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

def locate():
    cands = []
    if os.environ.get("LIBOQS_DIR"):
        cands.append(os.environ["LIBOQS_DIR"])
    if os.environ.get("LIBOQS_BUILD"):
        cands.append(os.environ["LIBOQS_BUILD"])
    cands.append(os.path.join(HERE, "vendor", "liboqs", "build"))
    for base in cands:
        inc = os.path.join(base, "include")
        for libname in ("liboqs.a", "liboqs.so"):
            lib = os.path.join(base, "lib", libname)
            if os.path.isfile(lib) and os.path.isdir(inc):
                return inc, lib
    return None, None

def compile_c(src, exe, inc, lib):
    cmd = ["cc", "-O3", "-Wall", "-Wextra", "-I" + inc,
           os.path.join(HERE, src), lib, "-lcrypto",
           "-Wl,-rpath," + os.path.dirname(lib), "-o", exe]
    print("compile_cmd:", " ".join(
        ["cc", "-O3", "-Wall", "-Wextra", "-I<liboqs>/include", src,
         "<liboqs>/lib/" + os.path.basename(lib), "-lcrypto",
         "-o", os.path.basename(exe)]))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr, file=sys.stderr)
        print("FATAL: compile failed for", src)
    return r.returncode

def main():
    scale = sys.argv[1] if len(sys.argv) > 1 else "1"
    mode = sys.argv[2] if len(sys.argv) > 2 else "all"
    inc, lib = locate()
    print("date_utc:", subprocess.run(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"],
        capture_output=True, text=True).stdout.strip())
    print("platform:", platform.platform())
    print("machine:", platform.machine())
    print("python:", platform.python_version())
    cc = subprocess.run(["cc", "--version"], capture_output=True, text=True)
    print("cc:", cc.stdout.splitlines()[0] if cc.stdout else "UNAVAILABLE")
    print("liboqs_build:", "present" if lib else "absent")
    if not lib:
        print("UNMEASURED: liboqs not found (set LIBOQS_DIR to a "
              "liboqs 0.16.0 install or build vendor/liboqs; see "
              "README). No timing numbers are reported without it.")
        return 2
    rc = 0
    with tempfile.TemporaryDirectory() as td:
        if mode in ("bench", "all"):
            exe = os.path.join(td, "bench_release_sig")
            if compile_c("bench_release_sig.c", exe, inc, lib):
                return 1
            r = subprocess.run([exe, scale], capture_output=True, text=True)
            sys.stdout.write(r.stdout); sys.stderr.write(r.stderr)
            rc = r.returncode
            if rc:
                return rc
        if mode in ("drill", "all"):
            exe = os.path.join(td, "release_sign")
            if compile_c("release_sign.c", exe, inc, lib):
                return 1
            r = subprocess.run(
                [sys.executable, os.path.join(HERE, "drill.py"), exe],
                capture_output=True, text=True)
            sys.stdout.write(r.stdout); sys.stderr.write(r.stderr)
            rc = r.returncode
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    print(f"peak_child_rss_kib: {ru.ru_maxrss}")
    print("harness_exit_code:", rc)
    return rc

if __name__ == "__main__":
    sys.exit(main())
