//! Shared runner and helpers for the day binaries in `src/bin`.

use std::fmt::Display;
use std::hint::black_box;
use std::time::{Duration, Instant};

/// Defines `main` for a day: `aoc::main!(part1, part2);`.
///
/// The input is `inputs/<binary name>.txt`. With no argument both parts run
/// with timings, `1` or `2` prints that part's bare answer, and `bench` times
/// each part over many runs.
#[macro_export]
macro_rules! main {
    ($part1:expr, $part2:expr) => {
        fn main() {
            let input_path = concat!(
                env!("CARGO_MANIFEST_DIR"),
                "/inputs/",
                env!("CARGO_BIN_NAME"),
                ".txt"
            );
            $crate::run(input_path, $part1, $part2);
        }
    };
}

pub fn run<A: Display, B: Display>(
    input_path: &str,
    part1: impl Fn(&str) -> A,
    part2: impl Fn(&str) -> B,
) {
    let input = std::fs::read_to_string(input_path)
        .unwrap_or_else(|error| panic!("cannot read {input_path}: {error}"));
    let input = input.trim_end();

    match std::env::args().nth(1).as_deref() {
        None => {
            timed("part 1", || part1(input));
            timed("part 2", || part2(input));
        }
        Some("1") => println!("{}", part1(input)),
        Some("2") => println!("{}", part2(input)),
        Some("bench") => {
            bench("part 1", || part1(input));
            bench("part 2", || part2(input));
        }
        Some(other) => panic!("unknown argument '{other}': expected 1, 2 or bench"),
    }
}

fn timed<A: Display>(label: &str, part: impl Fn() -> A) {
    let start = Instant::now();
    let answer = part();
    println!("{label}: {answer}  ({:.2?})", start.elapsed());
}

fn bench<A>(label: &str, part: impl Fn() -> A) {
    const BUDGET: Duration = Duration::from_secs(2);
    const MAX_RUNS: usize = 10_000;

    let mut times = Vec::new();
    let begin = Instant::now();
    while times.is_empty() || (begin.elapsed() < BUDGET && times.len() < MAX_RUNS) {
        let start = Instant::now();
        black_box(part());
        times.push(start.elapsed());
    }
    times.sort();
    println!(
        "{label}: median {:.2?}, fastest {:.2?}  ({} runs)",
        times[times.len() / 2],
        times[0],
        times.len()
    );
}

/// Every integer in the text, in order, whatever separates them:
/// `ints("x=3, y=-12")` is `[3, -12]`. A `-` only counts as a sign when it
/// does not follow a digit, so `"1-3"` is `[1, 3]`.
pub fn ints(text: &str) -> Vec<i64> {
    let bytes = text.as_bytes();
    let mut found = Vec::new();
    let mut index = 0;
    while index < bytes.len() {
        if !bytes[index].is_ascii_digit() {
            index += 1;
            continue;
        }
        let negative = index > 0
            && bytes[index - 1] == b'-'
            && !(index > 1 && bytes[index - 2].is_ascii_digit());
        let start = index;
        while index < bytes.len() && bytes[index].is_ascii_digit() {
            index += 1;
        }
        let value: i64 = text[start..index].parse().expect("integer fits in i64");
        found.push(if negative { -value } else { value });
    }
    found
}

/// A rectangular grid of bytes, addressed as `(row, column)`.
#[derive(Clone, PartialEq, Eq, Hash)]
pub struct Grid {
    cells: Vec<u8>,
    pub rows: usize,
    pub columns: usize,
}

pub type Position = (usize, usize);

pub const ORTHOGONAL: [(isize, isize); 4] = [(-1, 0), (0, 1), (1, 0), (0, -1)];
pub const AROUND: [(isize, isize); 8] = [
    (-1, -1),
    (-1, 0),
    (-1, 1),
    (0, -1),
    (0, 1),
    (1, -1),
    (1, 0),
    (1, 1),
];

impl Grid {
    pub fn parse(text: &str) -> Self {
        let lines: Vec<&str> = text.lines().collect();
        let columns = lines.first().map_or(0, |line| line.len());
        assert!(
            lines.iter().all(|line| line.len() == columns),
            "grid lines differ in length"
        );
        Self {
            cells: lines.iter().flat_map(|line| line.bytes()).collect(),
            rows: lines.len(),
            columns,
        }
    }

    pub fn get(&self, (row, column): Position) -> u8 {
        self.cells[row * self.columns + column]
    }

    pub fn set(&mut self, (row, column): Position, value: u8) {
        self.cells[row * self.columns + column] = value;
    }

    /// The position one `step` away, unless that leaves the grid.
    pub fn step(&self, (row, column): Position, (down, right): (isize, isize)) -> Option<Position> {
        let row = row.checked_add_signed(down)?;
        let column = column.checked_add_signed(right)?;
        (row < self.rows && column < self.columns).then_some((row, column))
    }

    /// The in-grid neighbours of a position, for `ORTHOGONAL` or `AROUND`.
    pub fn neighbours<'a>(
        &'a self,
        position: Position,
        steps: &'a [(isize, isize)],
    ) -> impl Iterator<Item = Position> + 'a {
        steps.iter().filter_map(move |&step| self.step(position, step))
    }

    pub fn positions(&self) -> impl Iterator<Item = Position> + use<> {
        let columns = self.columns;
        (0..self.rows).flat_map(move |row| (0..columns).map(move |column| (row, column)))
    }

    pub fn find(&self, value: u8) -> Option<Position> {
        self.positions().find(|&position| self.get(position) == value)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ints_reads_signs_and_ranges() {
        assert_eq!(ints("x=3, y=-12"), [3, -12]);
        assert_eq!(ints("1-3 a: -7"), [1, 3, -7]);
        assert_eq!(ints("no numbers"), []);
    }

    #[test]
    fn grid_addresses_and_neighbours() {
        let mut grid = Grid::parse("ab.\n..S");
        assert_eq!((grid.rows, grid.columns), (2, 3));
        assert_eq!(grid.get((0, 1)), b'b');
        assert_eq!(grid.find(b'S'), Some((1, 2)));
        grid.set((0, 0), b'#');
        assert_eq!(grid.get((0, 0)), b'#');
        assert_eq!(grid.step((0, 0), (-1, 0)), None);
        assert_eq!(
            grid.neighbours((0, 0), &ORTHOGONAL).collect::<Vec<_>>(),
            [(0, 1), (1, 0)]
        );
        assert_eq!(grid.neighbours((0, 1), &AROUND).count(), 5);
    }
}
