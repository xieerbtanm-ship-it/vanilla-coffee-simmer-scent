#!/usr/bin/env python3
"""Luxury Vanilla Coffee Room Scent Recipe — make.fun bounty entry.

Writes the exact entry text (UTF-8, single trailing newline, mode 0644)
to /output/entry.txt, creating /output if needed. Stdlib only.
"""

import os
import stat
import sys
from pathlib import Path

ENTRY = (
    "Vanilla-coffee simmer pot: 500 ml water, 20 g ground coffee, "
    "2 g vanilla extract, 1 cinnamon stick, 1 strip orange peel. "
    "Add water, coffee, cinnamon, and peel to a small saucepan. "
    "Bring just to a boil over medium heat, reduce to lowest simmer "
    "for 20 minutes. Keep water 2 cm above solids; never leave "
    "unattended; turn off after 20 minutes. Stir in vanilla off heat. "
    "Scent: warm vanilla, roasted coffee, subtle orange spice."
)

MIN_CHARS = 1
MAX_CHARS = 800
OUTPUT_DIR = Path("/output")
OUTPUT_PATH = OUTPUT_DIR / "entry.txt"
FILE_MODE = 0o644


def validate(text: str) -> None:
    """Gate the entry: type, 1-800 chars, single line, no edge whitespace."""
    if not isinstance(text, str):
        raise TypeError("entry must be a string")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry length {len(text)} outside {MIN_CHARS}-{MAX_CHARS} characters"
        )
    if text != text.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\n" in text or "\r" in text or "\x00" in text:
        raise ValueError("entry must be a single line without NUL bytes")
    # Ensure the text round-trips cleanly as UTF-8.
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry is not valid UTF-8 round-trip text")


def write_entry() -> Path:
    validate(ENTRY)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    data = (ENTRY + "\n").encode("utf-8")

    tmp_path = OUTPUT_PATH.with_suffix(".txt.tmp")
    try:
        with open(tmp_path, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_path, FILE_MODE)
        os.replace(tmp_path, OUTPUT_PATH)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()

    os.chmod(OUTPUT_PATH, FILE_MODE)

    # Read-back verification: exact bytes and exact permission bits.
    if OUTPUT_PATH.read_bytes() != data:
        raise RuntimeError("read-back verification failed: content mismatch")
    mode = stat.S_IMODE(OUTPUT_PATH.stat().st_mode)
    if mode != FILE_MODE:
        raise RuntimeError(f"unexpected mode {oct(mode)}, expected {oct(FILE_MODE)}")
    return OUTPUT_PATH


def main() -> int:
    write_entry()
    return 0


if __name__ == "__main__":
    sys.exit(main())
