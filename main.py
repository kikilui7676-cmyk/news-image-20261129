#!/usr/bin/env python3
"""Copy the finished front-page image into the grader output directory.

The image itself is built at authoring time and shipped in this repository
as entry.png. This program only copies it, then verifies the copy: PNG
signature, IHDR dimensions within the 1024x1024 gate, file size within the
1 MiB gate, and a sha256 match against the shipped file. Deterministic:
same bytes in, same bytes out, on every run. Standard library only.
"""

import hashlib
import os
import struct
import sys

IMAGE_NAME = "entry.png"
MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    sys.stderr.write("error: %s\n" % message)
    raise SystemExit(1)


def read_png_dimensions(data):
    if data[:8] != PNG_SIGNATURE:
        fail("entry.png is not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE_NAME)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read %s: %s" % (IMAGE_NAME, exc))
    width, height = read_png_dimensions(data)
    if width <= 0 or height <= 0:
        fail("image has non-positive dimensions %dx%d" % (width, height))
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        fail("image is %dx%d, over the 1024x1024 gate" % (width, height))
    if len(data) > MAX_BYTES:
        fail("image is %d bytes, over the 1 MiB gate" % len(data))
    digest = hashlib.sha256(data).hexdigest()
    target = os.path.join(out_dir, IMAGE_NAME)
    if os.path.isdir(target):
        fail("output path %s is a directory" % target)
    os.makedirs(out_dir, exist_ok=True)
    try:
        with open(target, "wb") as handle:
            for offset in range(0, len(data), 65536):
                handle.write(data[offset:offset + 65536])
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        fail("cannot write %s: %s" % (target, exc))
    with open(target, "rb") as handle:
        copied = handle.read()
    if hashlib.sha256(copied).hexdigest() != digest:
        fail("sha256 mismatch after copy")
    if len(copied) != len(data):
        fail("byte count changed after copy")
    copied_width, copied_height = read_png_dimensions(copied)
    if (copied_width, copied_height) != (width, height):
        fail("dimensions changed after copy")
    sys.stdout.write("wrote %s (%dx%d, %d bytes, sha256 %s)\n"
                     % (target, width, height, len(data), digest))


if __name__ == "__main__":
    main()
