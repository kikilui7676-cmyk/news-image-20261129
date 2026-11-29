#!/usr/bin/env python3
"""news-image-20261129 — sum up Sunday 29 November 2026's world news in one image.

Copies the pre-rendered entry.png (1024x1024, built from 45 verified stories
across 11 regions) into $MAKEFUN_OUTPUT_DIR/entry.png, verifying it first.
Standard library only. No network. Deterministic: both runs write identical bytes.
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

EXPECTED_SHA256 = "dea512160a0b583f94340de63b359af24df650caf8b6b1e2aa847c22018735ed"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024


def png_dimensions(data):
    """Read width/height from a PNG IHDR chunk (stdlib only)."""
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height, bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError("unexpected PNG format: bit depth %d, color type %d"
                         % (bit_depth, color_type))
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    try:
        with open(SOURCE, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        print("error: cannot read %s: %s" % (SOURCE, exc), file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("error: entry.png is %d bytes, over the 1 MiB cap" % len(data),
              file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print("error: sha256 mismatch: got %s" % digest, file=sys.stderr)
        return 1
    try:
        width, height = png_dimensions(data)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("error: expected 1024x1024, got %dx%d" % (width, height),
              file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    with open(out_path, "rb") as fh:
        written = fh.read()
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        print("error: written file failed re-verification", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (out_path, len(data), width, height, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
