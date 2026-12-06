#!/usr/bin/env python3
"""Cutest Cat Photo Contest — grader entry point (stdlib only).

Copies the pre-rendered entry.png (produced at build time by draw.py)
into $MAKEFUN_OUTPUT_DIR/entry.png (default /output). No third-party
imports: the grader sandbox has no Pillow, so this program only uses
the standard library. Guards: entry.png must be a valid PNG under the
1 MiB gate, and the copy is verified by sha256 before exiting 0.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    if not src.is_file():
        print("error: entry.png missing next to main.py", file=sys.stderr)
        return 1

    size = src.stat().st_size
    if size > 1_048_576:
        print(f"error: entry.png is {size} bytes, exceeds 1 MiB gate", file=sys.stderr)
        return 1

    with open(src, "rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n":
            print("error: entry.png is not a valid PNG", file=sys.stderr)
            return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"

    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    if sha256(src) != sha256(dst):
        print("error: copy failed verification (sha256 mismatch)", file=sys.stderr)
        return 1

    size = dst.stat().st_size
    print(f"OK wrote {dst} ({size} bytes, sha256 {sha256(dst)[:16]}...)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
