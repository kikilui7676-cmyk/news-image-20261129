#!/usr/bin/env python3
"""news-image-20261129 v5 entrypoint.

The front page was rendered locally into entry.png (1024x1024, one PNG).
This program only copies that file into $MAKEFUN_OUTPUT_DIR and checks
its sha256, so both grader runs write identical bytes. Stdlib only.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

ENTRY_SHA256 = "8eebd7c5a04d0eec033e0d2c2c016590970a476980c759754d79f18db1850bb8"
ENTRY_BYTES = 244067
MAX_BYTES = 1048576


def _digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _copy_checked(src, dst):
    if _digest(src) != ENTRY_SHA256:
        raise SystemExit("entry.png sha256 mismatch before copy")
    shutil.copyfile(src, dst)
    if _digest(dst) != ENTRY_SHA256:
        raise SystemExit("entry.png sha256 mismatch after copy")
    if os.path.getsize(dst) > MAX_BYTES:
        raise SystemExit("entry.png over 1 MiB")
    if os.path.getsize(dst) != ENTRY_BYTES:
        raise SystemExit("entry.png byte size changed")


def main(argv):
    try:
        out = Path(os.environ["MAKEFUN_OUTPUT_DIR"])
    except KeyError:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")
    out.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    _copy_checked(here / "entry.png", out / "entry.png")
    print("wrote entry.png sha256=" + ENTRY_SHA256)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
