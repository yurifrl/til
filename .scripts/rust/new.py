#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Create a new exercise directory from a template.

usage: new.py <path> [template]
       just new algorithms/two_sum aoc

<path> is relative to the directory you ran the script from, so `just new
two_sum` inside rust/algorithms/ creates rust/algorithms/two_sum/. The
template defaults to "default"; `just templates` lists them.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", help="exercise directory, relative to the caller")
    parser.add_argument("template", nargs="?", default="default",
                        help="template name (default: default)")
    parser.add_argument("--root", action="store_true",
                        help="treat <path> as relative to rust/ instead of the cwd")
    args = parser.parse_args()
    lib.new_exercise(args.path, args.template, root_relative=args.root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
