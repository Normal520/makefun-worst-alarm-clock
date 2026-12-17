#!/usr/bin/env python3
"""Write the entry image to /output/entry.png.

The artwork (entry.png, bundled beside this script) shows a useless
alarm clock desperately trying to wake a cat that is sleeping through
everything. This program simply copies it to the required output path.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024  # 1 MiB


def validate_png(path: str) -> str | None:
    """Return an error message if `path` is not a valid 1024x1024 PNG
    of at most 1 MiB, else None. Parses the signature and IHDR chunk
    with the standard library only."""
    size = os.path.getsize(path)
    if size == 0:
        return "bundled image is empty"
    if size > MAX_BYTES:
        return f"bundled image is {size} bytes, over the 1 MiB limit"
    with open(path, "rb") as fh:
        header = fh.read(33)  # signature + IHDR length/type + 13 data + CRC
    if len(header) < 33 or not header.startswith(PNG_SIGNATURE):
        return "bundled image is not a PNG (bad signature)"
    ihdr_len, ihdr_type = struct.unpack(">I4s", header[8:16])
    if ihdr_type != b"IHDR" or ihdr_len != 13:
        return "bundled image has no valid IHDR chunk"
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != EXPECTED_SIZE:
        return f"bundled image is {width}x{height}, expected 1024x1024"
    return None


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"missing bundled image: {SOURCE}", file=sys.stderr)
        return 1
    error = validate_png(SOURCE)
    if error:
        print(error, file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    os.chmod(OUTPUT, 0o644)
    print(f"wrote {OUTPUT} ({os.path.getsize(OUTPUT)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
