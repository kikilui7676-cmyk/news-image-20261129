#!/usr/bin/env python3
"""news-image-20261129 v3 — ship the pre-rendered front page.

The entry image (entry.png, 1024x1024, 320411 bytes) is authored in this
repository and committed alongside this program. This program does NOT
render anything: it only copies entry.png into $MAKEFUN_OUTPUT_DIR after
checking the competition gates (PNG magic, dimensions, size, sha256).

Usage:  MAKEFUN_OUTPUT_DIR=<dir> python3 main.py
"""

import hashlib
import os
import struct
import sys

ENTRY = "entry.png"
EXPECTED_SHA256 = "573c0676b71d1be0f349de3289e6dbb67f366abd27a00bd92b409f066bd61262"
MAX_BYTES = 1_048_576  # 1 MiB
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data):
    """Return (width, height) from the IHDR chunk, or fail loudly."""
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        raise SystemExit("entry.png is not a PNG file (bad magic)")
    if data[12:16] != b"IHDR":
        raise SystemExit("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    bit_depth = data[24]
    color_type = data[25]
    if bit_depth != 8 or color_type not in (2, 6):
        raise SystemExit(
            "entry.png is not 8-bit RGB/RGBA (depth %d, color %d)"
            % (bit_depth, color_type)
        )
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")

    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, ENTRY)
    with open(src, "rb") as f:
        data = f.read()

    if len(data) > MAX_BYTES:
        raise SystemExit(
            "entry.png is %d bytes, over the 1 MiB cap" % len(data)
        )
    width, height = png_dimensions(data)
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise SystemExit(
            "entry.png is %dx%d, over the 1024x1024 cap" % (width, height)
        )
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(
            "entry.png sha256 mismatch: refusing to ship a changed image"
        )

    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, ENTRY)
    if os.path.abspath(dst) == os.path.abspath(src):
        raise SystemExit("MAKEFUN_OUTPUT_DIR is the source directory")
    with open(dst, "wb") as f:
        f.write(data)

    # Read the copy back and prove it is byte-identical to the source.
    with open(dst, "rb") as f:
        written = f.read()
    if hashlib.sha256(written).hexdigest() != digest:
        raise SystemExit("written copy failed its sha256 re-check")
    if len(written) != len(data):
        raise SystemExit("written copy size does not match the source")

    print(
        "wrote %s (%d bytes, %dx%d, sha256 %s)"
        % (dst, len(data), width, height, digest)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
