#!/usr/bin/env python3
"""The Night Shift, v2: the 3 a.m. regular.

Entry for the Make.fun bounty "One Image: A Cat Working the Night
Shift at a Convenience Store"
(u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5).

The picture: a chubby orange tabby in an oversized teal uniform and
tilted cap behind the checkout counter at 3 a.m., half-lidded and
deadpan like it has done this job for years, scanning a tiny wedge
of cheese for its only customer -- a sleepy grey mouse in a striped
scarf, solemnly holding up a single gold coin to pay. Snack shelves
behind, crescent moon in the window. One cat, one customer, one
glance.

This program writes that square 1024x1024 picture (JPEG bytes, which
the gate accepts for /output/entry.png) from entry.jpg shipped in
this repository to /output/entry.png, after checking the gate's
contract itself: a whole JPEG, at most 1 MiB, exactly 1024x1024.
"""

import os
import struct
import sys

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # gate limit: at most 1 MiB
OUTPUT_PATH = "/output/entry.png"


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from the JPEG frame header.

    Walks the marker segments after the start-of-image marker until
    a start-of-frame segment (SOF0, SOF1 or SOF2) carries the size.
    Raises ValueError on anything that is not a complete JPEG.
    """
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        raise ValueError("entry image is not a JPEG (missing SOI marker)")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("entry image is not a complete JPEG (missing EOI)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG marker at offset {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start-of-frame segments
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        segment_length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if segment_length < 2:
            raise ValueError(f"bad JPEG segment length at offset {pos}")
        pos += 2 + segment_length
    raise ValueError("no JPEG start-of-frame segment found")


def load_entry() -> bytes:
    """Read entry.jpg from beside this file and validate the gate."""
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.jpg")
    with open(source, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry image is {len(data)} bytes, over 1 MiB")
    width, height = jpeg_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"entry image is {width}x{height}, not 1024x1024")
    return data


def main() -> int:
    data = load_entry()
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(data)
    # Second pass: read the written file back and re-check the gate
    # contract on what actually landed, not just on the source bytes.
    with open(OUTPUT_PATH, "rb") as handle:
        written = handle.read()
    if written != data:
        raise ValueError("written entry differs from the validated source")
    width, height = jpeg_dimensions(written)
    print(
        f"wrote {OUTPUT_PATH}: {len(written)} bytes, "
        f"{width}x{height} JPEG, gate contract verified"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
