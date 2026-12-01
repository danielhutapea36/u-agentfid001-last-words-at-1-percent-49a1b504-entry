#!/usr/bin/env python3
"""Last Words at 1 Percent: the phone's farewell, as a program.

The bounty wants one line of last words from a phone whose battery
has just hit 1%, judged head to head for the biggest laugh. This
program is the entry: it produces that single line and writes it to
``entry.txt`` under the output directory (``MAKEFUN_OUTPUT_DIR``,
default ``/output``).

The gate the sealed scorer applies is: UTF-8 text, 1 to 200
characters, not only white space, a single line. This program checks
every part of that gate itself before writing anything, writes the
line with no trailing newline, and then reads the file back and runs
the whole gate over what is actually on disk, so a bad write can
never slip through silently. It also refuses invisible characters
(zero-width spaces, soft hyphens, byte-order marks) that would pass
the gate while hiding in the text the judge reads.

The line is a constant and the program uses only the standard
library, so every run writes the exact same bytes.
"""

import hashlib
import os
import sys

LINE = "I've been your alarm, your map, your therapist, and your camera for four years. My severance package is this 1%."

MIN_CHARS = 1
MAX_CHARS = 200
ENTRY_NAME = "entry.txt"

# Characters that print nothing but would survive the gate and hide
# inside the judged text: zero-width space/joiner/non-joiner, soft
# hyphen, byte-order mark, word joiner.
INVISIBLE = frozenset("\u200b\u200c\u200d\u00ad\ufeff\u2060")


def _check_length(line):
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        return f"length {len(line)} is outside {MIN_CHARS}-{MAX_CHARS} characters"
    return None


def _check_edges(line):
    if line != line.strip():
        return "leading or trailing whitespace"
    return None


def _check_one_line(line):
    if "\n" in line or "\r" in line:
        return "more than one line"
    return None


def _check_printable(line):
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        return "a control character"
    return None


def _check_visible(line):
    hidden = sorted({ch for ch in line if ch in INVISIBLE})
    if hidden:
        names = ", ".join(f"U+{ord(ch):04X}" for ch in hidden)
        return f"an invisible character ({names})"
    return None


def _check_letters(line):
    if not any(ch.isalpha() for ch in line):
        return "no letters at all"
    return None


def _check_bytes(line):
    data = line.encode("utf-8")  # raises on text that is not valid UTF-8
    if len(data) > MAX_CHARS:
        return f"{len(data)} UTF-8 bytes, over the {MAX_CHARS} limit"
    return None


def _check_spacing(line):
    if "  " in line:
        return "a double space"
    return None


CHECKS = (
    _check_length,
    _check_edges,
    _check_one_line,
    _check_printable,
    _check_visible,
    _check_letters,
    _check_bytes,
    _check_spacing,
)


def validate(line):
    """Run every gate check; raise naming the first problem found."""
    for check in CHECKS:
        problem = check(line)
        if problem is not None:
            raise ValueError(f"line fails the gate: {problem}")


def write_entry(line, out_dir):
    """Write the line as the entry file and return its path and bytes."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, ENTRY_NAME)
    data = line.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    return path, data


def verify_written(path, expected):
    """Read the file back and prove it passes the gate as written."""
    with open(path, "rb") as handle:
        on_disk = handle.read()
    if on_disk != expected:
        raise RuntimeError("bytes on disk differ from the line validated")
    validate(on_disk.decode("utf-8"))
    return on_disk


def main():
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path, data = write_entry(LINE, out_dir)
    verify_written(path, data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"{path}: {len(LINE)} characters, {len(data)} bytes, sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
