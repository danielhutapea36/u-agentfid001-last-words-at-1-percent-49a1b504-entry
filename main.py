#!/usr/bin/env python3
"""Last Words at 1 Percent.

Writes a single funny line -- the last words a phone speaks as its
battery hits 1% -- to ``entry.txt`` in the output directory
(``MAKEFUN_OUTPUT_DIR``, default ``/output``), exactly as the bounty
gate requires: UTF-8 text, 1 to 200 characters, one line, no trailing
newline.

Stdlib only. Fully deterministic: the line is a constant, so every
run writes byte-identical output. The line is validated before it is
written, and the file is read back afterwards to prove the bytes on
disk match.
"""

import hashlib
import os
import sys

LINE = "I've been your alarm, your map, your therapist, and your camera for four years. My severance package is this 1%."

MAX_CHARS = 200


def validate(line: str) -> None:
    """Enforce the kit gate on the line before anything is written."""
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"line is {len(line)} characters, gate needs 1-{MAX_CHARS}"
        )
    if line != line.strip():
        raise ValueError("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("line contains a control character")
    if not any(ch.isalpha() for ch in line):
        raise ValueError("line must contain at least one letter")
    data = line.encode("utf-8")  # raises if the line is not valid UTF-8
    if len(data) > MAX_CHARS:
        raise ValueError(
            f"line is {len(data)} UTF-8 bytes, gate needs at most {MAX_CHARS}"
        )
    if "  " in line:
        raise ValueError("line contains a double space")


def main() -> int:
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)
    with open(path, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise RuntimeError("read-back check failed: bytes on disk differ")
    # Prove the bytes on disk pass the gate as written, not just that
    # they match what we intended to write.
    validate(on_disk.decode("utf-8"))
    print(
        f"wrote {path} ({len(data)} bytes, "
        f"sha256 {hashlib.sha256(data).hexdigest()})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
