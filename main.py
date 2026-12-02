"""Where the GPS finally gives up: emit the one-liner.

Flow:
  - find entry.txt next to this script and read its raw bytes;
  - decode as UTF-8 and run the bounty gate over the text
    (one line, 1-200 characters, no whitespace at either edge);
  - write those same bytes to $MAKEFUN_OUTPUT_DIR/entry.txt,
    defaulting to /output, and confirm the copy is identical.

Uses only the Python standard library.
"""

import os
import sys
from pathlib import Path

CHAR_CAP = 200
DEFAULT_OUTPUT = "/output"


def complain(message: str) -> int:
    sys.stderr.write(f"error: {message}\n")
    return 1


def resolve_paths():
    """Return (source entry.txt, output directory) for this run."""
    here = Path(__file__).resolve().parent
    source = here / "entry.txt"
    raw_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    out_dir = Path(raw_dir) if raw_dir else Path(DEFAULT_OUTPUT)
    return source, out_dir


def read_and_check(source: Path):
    """Return (raw bytes, text) after the gate, or None + message."""
    if not source.is_file():
        return None, "entry.txt is missing next to main.py"
    try:
        blob = source.read_bytes()
    except OSError as exc:
        return None, f"cannot read entry.txt: {exc}"
    if not blob:
        return None, "entry.txt is empty"
    try:
        text = blob.decode("utf-8")
    except UnicodeDecodeError as exc:
        return None, f"entry.txt is not valid UTF-8: {exc}"
    if text.strip() == "":
        return None, "entry is only whitespace"
    if len(text) > CHAR_CAP:
        return None, (
            f"entry is {len(text)} characters, "
            f"over the {CHAR_CAP}-character limit"
        )
    if "\n" in text or "\r" in text:
        return None, "entry must be a single line"
    if text != text.strip():
        return None, "entry must not start or end with whitespace"
    return (blob, text), None


def copy_validated(blob: bytes, out_dir: Path):
    """Write blob to <out_dir>/entry.txt and confirm the copy."""
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    if target.is_dir():
        return None, f"{target} is a directory, cannot write entry there"
    try:
        target.write_bytes(blob)
    except OSError as exc:
        return None, f"cannot write {target}: {exc}"
    try:
        written = target.read_bytes()
    except OSError as exc:
        return None, f"cannot re-read {target}: {exc}"
    if written != blob:
        return None, "output does not match entry.txt"
    return target, None


def main() -> int:
    source, out_dir = resolve_paths()
    checked, problem = read_and_check(source)
    if problem is not None:
        return complain(problem)
    blob, text = checked
    target, problem = copy_validated(blob, out_dir)
    if problem is not None:
        return complain(problem)
    print(f"wrote {len(text)}-character entry to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
