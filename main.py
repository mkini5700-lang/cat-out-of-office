#!/usr/bin/env python3
"""Write the cat's out-of-office auto-reply to /output/entry.txt.

Deterministic and offline: the entry is a fixed one-liner. The output
directory defaults to /output and can be overridden with OUTPUT_DIR
for local testing.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "Auto-reply: my human is on holiday. I have taken their chair, "
    "their side of the bed, and this inbox; the sofa is still under negotiation."
)

MIN_CHARS = 1
MAX_CHARS = 200


def validate(entry: str) -> str:
    """Return the entry unchanged, or raise ValueError if it breaks the rules."""
    if not isinstance(entry, str):
        raise ValueError("entry must be a string")
    if entry != entry.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if not entry:
        raise ValueError("entry must not be empty")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    # The limit is on UTF-8 characters; reject anything that is not
    # cleanly encodable as UTF-8 before counting.
    entry.encode("utf-8", errors="strict")
    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {len(entry)}"
        )
    return entry


def write_entry(output_dir: Path, entry: str) -> Path:
    """Atomically write entry + newline to <output_dir>/entry.txt, mode 0644."""
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.txt"
    data = (entry + "\n").encode("utf-8")

    fd, tmp_name = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        # mkstemp creates the file 0600; the grader must be able to read
        # the result, so widen to 0644 before it becomes entry.txt.
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target)
        os.chmod(target, 0o644)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise
    return target


def main() -> None:
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    write_entry(output_dir, validate(ENTRY))


if __name__ == "__main__":
    main()
