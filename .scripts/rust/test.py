#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run the tests of one exercise, or of the whole package.

usage: test.py                                  cargo test, everything
       test.py sorted-squared-array             that exercise's bin only
       test.py algoexpert/two-number-sum        same, path form
       test.py two-number-sum sample_case       only the tests matching a name

The exercise is found by matching the Cargo.toml [[bin]] targets that end in
_<name>, so both `two_number_sum` and `algomonster/two_sum` resolve.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", nargs="?", default="",
                        help="exercise name or path; empty runs everything")
    parser.add_argument("filter", nargs="?", default="",
                        help="test name filter, passed to cargo test")
    args = parser.parse_args()

    name = re.sub(r"^(algoexpert|algomonster)/", "", args.name).removesuffix(".rs")
    if not name:
        sys.stdout.flush()
        lib.exec_cargo("test")

    entries = lib.bin_entries()
    matches = [bin for bin, _ in entries if bin.endswith(f"_{name}")]
    if not matches:
        print(f"no such exercise: {name}", file=sys.stderr)
        print("available:", file=sys.stderr)
        for path in sorted(p for _, p in entries if (lib.ROOT / p).exists()):
            print(path.removesuffix("/main.rs"), file=sys.stderr)
        return 1
    if len(matches) > 1:
        print(f"ambiguous: {name} matches {' '.join(matches)}", file=sys.stderr)
        return 1

    sys.stdout.flush()
    lib.exec_cargo("test", "--bin", matches[0], *([args.filter] if args.filter else []))
    return 0


if __name__ == "__main__":
    sys.exit(main())
