# Advent of Code 2026

One file per day in `src/bin`, shared helpers in `src/lib.rs`, commands in the `justfile`, tools in `mise.toml`.

## Once

Log in at adventofcode.com, copy the value of the `session` cookie from the
browser's developer tools, and save it in `.env` here (it is gitignored):

```sh
echo 'ADVENT_OF_CODE_SESSION=<cookie value>' > .env
```

## Each day

```sh
just start        # today's puzzle; or: just start 3
```

This fetches the input (`inputs/day03.txt`) and the puzzle text
(`puzzles/day03.md`), creates `src/bin/day03.rs` with the puzzle's first
example already in `EXAMPLE` and the whole description above it as a `//!`
comment. A day that already exists keeps its code; only a missing description
is added above it. Run `just watch` to re-run the day's tests on
every save: set the expected answer in the test, write `part1`, watch it go
green.

| Command | What it does |
| --- | --- |
| `just solve` | Both parts on the real input, with timings |
| `just submit 1` | Run part 1 on the real input and submit the answer |
| `just read` | Refresh and show the puzzle text (part 2 after part 1 is accepted) |
| `just watch` | Re-run the day's tests on every save |
| `just test` | The day's tests once |
| `just bench` | Median and fastest time per part over many runs |

Every command takes a day as its last argument and otherwise uses the latest
day started. Inputs and puzzle text stay out of git, as the site asks.
