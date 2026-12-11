#!/usr/bin/env python3
"""The Fridge at 3 A.M. — "Code Green: the lettuce won't make it to morning."

One frame, one joke: while the kitchen sleeps, the food runs a secret
emergency room on the bottom shelf. A wilting lettuce lies on a butter-dish
stretcher under a cheese-slice blanket; the milk carton doctor listens with
a stethoscope, an egg nurse holds an orange-juice IV drip, a pickle
paramedic wheels in the oxygen, a tomato aims the operating lamp, and two
eggs watch from the shelf above, one covering its eyes. The clock in the
dark says three.

The scene is an original illustration made for this bounty and shipped in
this repository as scene.jpg (1024x1024 JPEG, well under the 1 MiB gate).
This program validates the asset's JPEG structure and dimensions from its
own bytes, then writes it to /output/entry.png exactly as the harness asks
(the gate accepts a whole PNG or JPEG there). Standard library only, no
network, deterministic: two runs write byte-identical output.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCENE = os.path.join(HERE, "scene.jpg")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024  # the gate's square: at most 1024 by 1024 pixels


def jpeg_size(data):
    """Return (width, height) by walking JPEG segments to the frame header."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("scene.jpg is not a JPEG (missing SOI marker)")
    i = 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            raise ValueError(f"lost JPEG segment sync at byte {i}")
        marker = data[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        # SOF0/SOF1/SOF2 carry precision, height, width.
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        i += 2 + length
    raise ValueError("no JPEG frame header found")


def main(argv):
    out_path = argv[1] if len(argv) > 1 else "/output/entry.png"
    with open(SCENE, "rb") as fh:
        data = fh.read()
    if data[-2:] != b"\xff\xd9":
        raise ValueError("scene.jpg is truncated (missing EOI marker)")
    if len(data) > MAX_BYTES:
        raise ValueError(f"scene.jpg is {len(data)} bytes, over the 1 MiB gate")
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"scene.jpg is {width}x{height}, over 1024x1024")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(data)
    print(f"wrote {out_path}: {width}x{height} JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
