#!/usr/bin/env python3
"""Copy the pre-rendered front page to the grader output directory.

The image (entry.png, 1024x1024, under 1 MiB) was rendered locally during
the build session and is shipped in this repository. This program does no
rendering: it only copies the file, verifies its sha256, and enforces the
competition gate (PNG, at most 1024x1024 px, at most 1 MiB) before writing.
Standard library only; deterministic, byte-identical on every run.
"""

import hashlib
import os
import shutil
import struct
import sys

ENTRY = "entry.png"
MAX_BYTES = 1048576
MAX_DIM = 1024
EXPECTED_SHA256 = "a8c10a7ece507558db88483534a88d9dd5c64570aa0e2d30585c94c01d31f3d1"


def png_dimensions(path):
    with open(path, "rb") as fh:
        header = fh.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    if not os.path.isfile(source):
        print("entry.png missing from repository", file=sys.stderr)
        return 1
    size = os.path.getsize(source)
    if size > MAX_BYTES:
        print("entry.png is %d bytes, exceeds 1 MiB" % size, file=sys.stderr)
        return 1
    width, height = png_dimensions(source)
    if width > MAX_DIM or height > MAX_DIM:
        print("entry.png is %dx%d, exceeds 1024x1024" % (width, height),
              file=sys.stderr)
        return 1
    if sha256_file(source) != EXPECTED_SHA256:
        print("entry.png sha256 mismatch", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, dest)
    if sha256_file(dest) != EXPECTED_SHA256:
        print("copied entry.png sha256 mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, %dx%d)" % (dest, size, width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
