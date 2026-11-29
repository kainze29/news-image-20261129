#!/usr/bin/env python3
"""Entry program for the news-image-20261129 bounty.

The image this entry judges is the front page stored beside this file
as news.jpg: one 1024x1024 page summing up the world's news of Sunday
29 November 2026. All this program does is place an exact copy of it
at /output/entry.png.

Before writing anything it inspects the file itself: the bytes must
open with the JPEG start marker and close with the end marker, the
file must fit the bounty's one-mebibyte ceiling, and the width and
height taken from the JPEG frame header must each be 1024 or less.
The program takes no input, reaches for no network and generates
nothing, so two runs always produce the same bytes.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "news.jpg")
DEST_DIR = "/output"
DEST = os.path.join(DEST_DIR, "entry.png")

JPEG_START = b"\xff\xd8"
JPEG_END = b"\xff\xd9"
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def read_source():
    """Return the bytes of news.jpg, or None when it cannot be read."""
    try:
        with open(SOURCE, "rb") as handle:
            return handle.read()
    except OSError as exc:
        print("cannot read %s: %s" % (SOURCE, exc), file=sys.stderr)
        return None


def frame_size(data):
    """Return (width, height) from the first JPEG frame header.

    Steps through the marker segments after the start marker, skipping
    standalone markers and jumping over each segment by its stated
    length, until a start-of-frame marker (SOF0, SOF1 or SOF2) is
    found. Returns None when no frame header turns up.
    """
    offset = 2
    while offset + 9 <= len(data):
        if data[offset] != 0xFF:
            return None
        code = data[offset + 1]
        if code in (0xD8, 0xD9) or 0xD0 <= code <= 0xD7:
            offset += 2
            continue
        length = int.from_bytes(data[offset + 2:offset + 4], "big")
        if code in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[offset + 5:offset + 7], "big")
            width = int.from_bytes(data[offset + 7:offset + 9], "big")
            return width, height
        offset += 2 + length
    return None


def main():
    data = read_source()
    if data is None:
        return 1
    if len(data) > MAX_BYTES:
        print("news.jpg is %d bytes, over the 1 MiB ceiling"
              % len(data), file=sys.stderr)
        return 1
    if not data.startswith(JPEG_START) or not data.endswith(JPEG_END):
        print("news.jpg is not a whole JPEG file", file=sys.stderr)
        return 1
    size = frame_size(data)
    if size is None:
        print("no JPEG frame header found in news.jpg", file=sys.stderr)
        return 1
    if size[0] > MAX_SIDE or size[1] > MAX_SIDE:
        print("news.jpg is %dx%d, over the 1024x1024 ceiling"
              % size, file=sys.stderr)
        return 1
    os.makedirs(DEST_DIR, exist_ok=True)
    with open(DEST, "wb") as handle:
        handle.write(data)
    print("wrote %s: %dx%d, %d bytes, sha256 %s"
          % (DEST, size[0], size[1], len(data),
             hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
