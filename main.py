#!/usr/bin/env python3
"""gps-no-idea: write the chosen one-liner to /output/entry.txt.

Guards:
- exact character count (113) and byte count (113, ASCII text)
- sha256 verify-after-write against the expected digest
- output mode forced to 0644 before exit
- exits non-zero if anything does not match exactly
"""

import hashlib
import os
import stat
import sys

TEXT = (
    "In 200 metres, turn left, then immediately turn right, "
    "then admit you should have listened to me three exits ago."
)

EXPECTED_CHARS = 113
EXPECTED_BYTES = 113
EXPECTED_SHA256 = "dff9011ac87e9692c46b32d18c85ffdd5cf49152059ed3625164d8d518a07420"

OUTPUT_PATH = "/output/entry.txt"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    # Guards on the source text itself.
    if len(TEXT) != EXPECTED_CHARS:
        fail(f"char count {len(TEXT)} != expected {EXPECTED_CHARS}")
    encoded = TEXT.encode("utf-8")
    if len(encoded) != EXPECTED_BYTES:
        fail(f"byte count {len(encoded)} != expected {EXPECTED_BYTES}")

    # Write directly (no tempfile-then-rename) with explicit UTF-8.
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(TEXT)

    # Mode must be 0644 before exit.
    os.chmod(OUTPUT_PATH, 0o644)

    # Post-write mode check: fail loudly if the mode is not 0644
    # (e.g. umask or a filesystem quirk silently changed it).
    actual_mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if actual_mode != 0o644:
        fail(f"output mode {oct(actual_mode)} != expected 0o644")
    if os.path.getsize(OUTPUT_PATH) != EXPECTED_BYTES:
        fail(f"output size {os.path.getsize(OUTPUT_PATH)} != "
             f"expected {EXPECTED_BYTES} bytes")

    # Verify-after-write: read back and compare bytes + sha256.
    with open(OUTPUT_PATH, "rb") as f:
        actual = f.read()
    if actual != encoded:
        fail("output bytes do not match the chosen text")
    digest = hashlib.sha256(actual).hexdigest()
    if digest != EXPECTED_SHA256:
        fail(f"sha256 mismatch: {digest} != {EXPECTED_SHA256}")

    print(f"Wrote {OUTPUT_PATH}: {len(TEXT)} chars, "
          f"sha256 {digest}, mode 0644")


if __name__ == "__main__":
    main()
