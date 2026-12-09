#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Name an Advent of Code day: as the binary it lives in, or as a number.

usage: aoc_day.py [day]            -> day02  (the highest day started when omitted)
       aoc_day.py [day] --number   -> 2

Imported by the other aoc_* scripts, so it also owns the year they work on.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import AOC, die

YEAR = os.environ.get("AOC_YEAR") or "2026"
BINS = AOC / "src" / "bin"


def started() -> list[int]:
    """Days that already have a src/bin/dayNN.rs."""
    return sorted(int(m.group(1)) for p in BINS.glob("day[0-9][0-9].rs")
                  if (m := re.fullmatch(r"day(\d\d)\.rs", p.name)))


def number(day: str = "") -> int:
    """The day as an int; the highest started one when <day> is empty."""
    if not day:
        done = started()
        if not done:
            die("no day started yet: run 'just start <day>'")
        return done[-1]
    digits = day.strip().removeprefix("day").lstrip("0") or "0"
    if not digits.isdigit() or not 1 <= int(digits) <= 25:
        die(f"not a day: {day!r}")
    return int(digits)


def name(day: str = "") -> str:
    """The cargo target for <day>: day02."""
    return f"day{number(day):02d}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("day", nargs="?", default="")
    parser.add_argument("--number", action="store_true",
                        help="print the bare day instead of the binary name")
    args = parser.parse_args()
    print(number(args.day) if args.number else name(args.day))
    return 0


if __name__ == "__main__":
    sys.exit(main())
