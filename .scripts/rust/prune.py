#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Drop [[bin]] entries whose file is gone.

A [[bin]] pointing at a missing file breaks every cargo command in the
package, so `just new` and `just add` prune before they touch Cargo.toml.
Run `just prune` to do it on its own.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-q", "--quiet", action="store_true",
                        help="do not name each dropped entry")
    args = parser.parse_args()
    lib.prune(quiet=args.quiet)
    return 0


if __name__ == "__main__":
    sys.exit(main())
