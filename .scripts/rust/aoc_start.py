#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Start a day: fetch its input and puzzle text, write src/bin/dayNN.rs.

usage: aoc_start.py [day]        (today's puzzle in December, else skipped)

The file is copied from template/day.rs with the puzzle's first code block,
which is nearly always its example, dropped into EXAMPLE, and the puzzle text
above it as a `//!` comment. A day that already exists keeps its code: only a
missing description is added.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aoc_day
import aoc_puzzle
from lib import AOC, die

TEMPLATE = AOC / "template" / "day.rs"
MARKER = "__EXAMPLE__"


def today() -> int:
    """The day now live on adventofcode.com (midnight US Eastern), else die."""
    now = datetime.now(ZoneInfo("America/New_York"))
    if now.strftime("%Y-%m") != f"{aoc_day.YEAR}-12":
        die(f"it is not December {aoc_day.YEAR}: say which day, e.g. 'just start 1'")
    return now.day


def example_of(puzzle: Path) -> str:
    """The lines of <puzzle>'s first fenced code block, fences excluded."""
    if not (puzzle.is_file() and puzzle.stat().st_size):
        return ""
    out: list[str] = []
    fences = 0
    for line in puzzle.read_text().splitlines():
        if line.startswith("```"):
            fences += 1
            continue
        if fences == 1:
            out.append(line)
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("day", nargs="?", default="")
    args = parser.parse_args()

    day = aoc_day.number(args.day) if args.day else today()
    name = f"day{day:02d}"
    file = AOC / "src" / "bin" / f"{name}.rs"

    puzzle: Path | None = None
    try:
        _, puzzle = aoc_puzzle.fetch(day)
    except subprocess.CalledProcessError:
        print(f"could not fetch {name}: is your session cookie in .env? (see README)",
              file=sys.stderr)
        print(f"carrying on without input and puzzle text; 'just read {day}' "
              f"fetches them later", file=sys.stderr)

    desc = aoc_puzzle.description(puzzle) if puzzle else ""

    if file.exists():
        text = file.read_text()
        if desc and not text.startswith("//!"):
            file.write_text(f"{desc}\n\n{text}")
            print(f"described {file.relative_to(AOC)} (its code was left alone)")
        else:
            print(f"{file.relative_to(AOC)} already exists, leaving it alone")
        return 0

    example = example_of(puzzle) if puzzle else ""
    body = TEMPLATE.read_text().replace(MARKER, example)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(f"{desc}\n\n{body}" if desc else body)
    print(f"created {file.relative_to(AOC)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
