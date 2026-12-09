#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Add a crate dependency to the rust package.

usage: add.py rand
       just add rand

Prunes dead [[bin]] entries first, then hands the rest of the arguments to
`cargo add`, so flags like --dev keep working.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib


def main() -> int:
    args = sys.argv[1:]
    if not args:
        lib.die("usage: add.py <crate> [cargo add flags]")
    lib.prune()
    sys.stdout.flush()
    lib.exec_cargo("add", *args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
