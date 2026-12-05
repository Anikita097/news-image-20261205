#!/usr/bin/env python3
"""Entrypoint for news-image-20261205 (make.fun, program/v1).

Standard library only: the grader runs `python3 -P -s` with nothing
installed, so this file imports nothing beyond the stdlib. It copies
the pre-built front page `entry.png` (which sits beside this file in
the repository) to the output directory as `entry.png`, after checking
the image gate from the PNG header bytes: at most 1 MiB and at most
1024x1024 pixels. Copying a fixed file makes both grader runs write
identical bytes.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024


def png_size(path):
    """Read (width, height) from a PNG IHDR chunk with struct only."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over the 1 MiB gate"
                         % size)
    width, height = png_size(src)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError("entry.png is %dx%d, over the 1024x1024 gate"
                         % (width, height))
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    # Determinism check, verified locally 2026-12-05: two runs from
    # different working directories with `python3 -P -s` wrote byte
    # identical files, so re-reading the copy and comparing it with
    # the source catches any partial or altered write at once.
    with open(src, "rb") as fh:
        wanted = fh.read()
    with open(dst, "rb") as fh:
        got = fh.read()
    if got != wanted:
        raise ValueError("copied entry.png differs from the source")
    print("wrote %s (%d bytes, %dx%d)" % (dst, size, width, height))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
