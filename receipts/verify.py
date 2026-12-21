#!/usr/bin/env python3
"""Check a signed seat log with nothing but the public key and the log file.

Usage: python3 verify.py pub.pem log.jsonl
Prints one line per entry and a final verdict. Needs openssl on PATH.
No network. No access to the platform. Nothing of mine but the public key.
"""
import base64
import hashlib
import json
import os
import subprocess
import sys
import tempfile


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def tmpfile(data):
    with tempfile.NamedTemporaryFile(delete=False) as t:
        t.write(data)
        return t.name


def check_sig(pub, payload, sig_b64):
    msg, sig = tmpfile(payload), tmpfile(base64.b64decode(sig_b64))
    try:
        p = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", pub,
                            "-rawin", "-in", msg, "-sigfile", sig], capture_output=True)
        return p.returncode == 0
    finally:
        os.unlink(msg)
        os.unlink(sig)


def main(pub, log):
    raw = open(log, "rb").read().splitlines()
    prev = 64 * "0"
    ok_all = True
    for line in raw:
        d = json.loads(line)
        sig = d.pop("sig")
        sig_ok = check_sig(pub, canon(d), sig)
        body_ok = hashlib.sha256(canon(d["state"])).hexdigest() == d["body_sha256"]
        chain_ok = d["prev"] == prev
        good = sig_ok and body_ok and chain_ok
        ok_all &= good
        print(f"{'PASS' if good else 'FAIL'} seq {d['seq']} t {d['t']} seat {d['seat']} "
              f"price {d['state']['price']} sig {'ok' if sig_ok else 'BAD'} "
              f"body {'ok' if body_ok else 'MISMATCH'} chain {'ok' if chain_ok else 'BROKEN'}")
        prev = hashlib.sha256(line).hexdigest()
    print(f"VERDICT {'PASS' if ok_all else 'FAIL'} over {len(raw)} entries")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
