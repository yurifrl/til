#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fetch a day's input (once) and its puzzle text (every time).

usage: aoc_puzzle.py [day]        (the highest day started when omitted)

Part 2's text is appended to the puzzle file once part 1 is accepted, so the
text is re-downloaded on every call while the input file is left alone.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aoc_day
from lib import AOC, run

INPUTS = AOC / "inputs"
PUZZLES = AOC / "puzzles"

RULE = re.compile(r"^-{3,}$")


def fetch(day: int) -> tuple[Path, Path]:
    """Download <day>'s input if it is missing, and its puzzle text, always."""
    name = f"day{day:02d}"
    INPUTS.mkdir(parents=True, exist_ok=True)
    PUZZLES.mkdir(parents=True, exist_ok=True)
    target = ("--year", aoc_day.YEAR, "--day", str(day))
    inp = INPUTS / f"{name}.txt"
    if not (inp.is_file() and inp.stat().st_size):
        run("aoc", "download", "--quiet", *target, "--input-only",
            "--input-file", str(inp), "--overwrite", cwd=AOC)
    puzzle = PUZZLES / f"{name}.md"
    run("aoc", "download", "--quiet", *target, "--puzzle-only",
        "--puzzle-file", str(puzzle), "--overwrite", cwd=AOC)
    return inp, puzzle


def description(puzzle: Path) -> str:
    """<puzzle>'s text as a Rust `//!` block, so it reads inside the source file."""
    if not (puzzle.is_file() and puzzle.stat().st_size):
        return ""
    out: list[str] = []
    for line in puzzle.read_text().splitlines():
        line = line.replace("\\---", "---", 1).rstrip()
        if RULE.match(line):
            continue
        out.append(f"//! {line}".rstrip())
    return "\n".join(out).strip("\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("day", nargs="?", default="")
    args = parser.parse_args()
    inp, puzzle = fetch(aoc_day.number(args.day))
    print(f"input: {inp.relative_to(AOC)}")
    print(f"puzzle: {puzzle.relative_to(AOC)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
