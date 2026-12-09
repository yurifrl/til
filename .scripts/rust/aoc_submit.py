#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run one part on the real input and submit what it prints.

usage: aoc_submit.py <part> [day]     (part 1 or 2; the highest day started
                                       when no day is given)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aoc_day
import aoc_puzzle
from lib import AOC, die, run


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("part", choices=("1", "2"))
    parser.add_argument("day", nargs="?", default="")
    args = parser.parse_args()

    name = aoc_day.name(args.day)
    day = aoc_day.number(args.day)
    answer = run("cargo", "run", "--quiet", "--release", "--bin", name,
                 "--", args.part, cwd=AOC, capture=True).strip()
    if not answer:
        die(f"{name} part {args.part} printed nothing to submit")

    print(f"submitting {name} part {args.part}: {answer}")
    run("aoc", "submit", "--year", aoc_day.YEAR, "--day", str(day),
        args.part, answer, cwd=AOC)
    # Part 2's text only exists once part 1 has been accepted.
    aoc_puzzle.fetch(day)
    return 0


if __name__ == "__main__":
    sys.exit(main())
