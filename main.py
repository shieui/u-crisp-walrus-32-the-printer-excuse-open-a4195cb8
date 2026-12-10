#!/usr/bin/env python3
"""Write one funny excuse line for why the printer never works exactly
when you need it most, to <output dir>/entry.txt.

Deterministic: the line is a fixed constant, so the output is byte-identical
on every run. Pure Python standard library, no network, no randomness,
no wall-clock dependence.

The entry line is validated before anything is written: it must be a
single non-blank line of 1-200 characters. The output directory comes from
MAKEFUN_OUTPUT_DIR when set, otherwise /output. After writing, the file
is read back and verified byte-identical to what was intended; any
mismatch (or any invalid input) fails loudly with a non-zero exit.
"""

import os
import sys

LINE = (
    "The printer printed 200 pages of coupons without blinking, "
    "then saw my boarding pass and died on the spot \u2014 "
    "it has a gift for knowing which page matters."
)

MIN_LEN = 1
MAX_LEN = 200


def fail(message: str) -> "SystemExit":
    print(f"error: {message}", file=sys.stderr)
    return SystemExit(1)


def validate_line(line: str) -> str:
    if not isinstance(line, str):
        raise SystemExit(fail("entry line is not a string"))
    if line != line.strip() or not line.strip():
        raise SystemExit(fail("entry line must be non-whitespace"))
    if "\n" in line or "\r" in line:
        raise SystemExit(fail("entry line must be a single line"))
    if not MIN_LEN <= len(line) <= MAX_LEN:
        raise SystemExit(
            fail(
                f"entry line must be {MIN_LEN}-{MAX_LEN} chars, "
                f"got {len(line)}"
            )
        )
    return line


def output_dir() -> str:
    override = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if override:
        return override
    return "/output"


def main() -> None:
    line = validate_line(LINE)
    payload = (line + "\n").encode("utf-8")

    directory = output_dir()
    try:
        os.makedirs(directory, exist_ok=True)
    except OSError as exc:
        raise SystemExit(fail(f"cannot create output dir {directory!r}: {exc}"))
    path = os.path.join(directory, "entry.txt")
    try:
        with open(path, "wb") as f:
            f.write(payload)
    except OSError as exc:
        raise SystemExit(fail(f"cannot write {path!r}: {exc}"))

    # Read back and verify the written output is byte-identical.
    try:
        with open(path, "rb") as f:
            written = f.read()
    except OSError as exc:
        raise SystemExit(fail(f"cannot read back {path!r}: {exc}"))
    if written != payload:
        raise SystemExit(
            fail(
                f"read-back verification failed for {path!r}: "
                f"wrote {len(payload)} bytes, read back {len(written)} bytes"
            )
        )
    print(f"wrote {len(payload)} bytes to {path}")


if __name__ == "__main__":
    main()
