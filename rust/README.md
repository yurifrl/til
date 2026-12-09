# Rust

Playground. Each exercise is one cargo binary: a directory with `main.rs` and
its tests next to it in `tests.rs`, wired by plain Rust module resolution
(`#[cfg(test)] mod tests;`) — no `#[path]`, no generated glue.

## Setup

```sh
mise install
mise run deps
```

## New exercise

```sh
just new algorithms/two_sum            # algorithms/two_sum/{main.rs,tests.rs}
just new two_sum                       # from rust/algorithms -> algorithms/two_sum/
just new algorithms/two_sum aoc        # from templates/aoc/
just templates                         # list templates
```

## Run and test — plain cargo

```sh
cargo run --bin algorithms_two_sum
cargo run --bin algorithms_two_sum -- arg1 arg2
cargo test --bin algorithms_two_sum
cargo test                             # everything
just test                              # the same `cargo test`
```

`cargo run` does not compile `tests.rs`; `cargo test` does.

## In vim

Neovim + rustaceanvim drives the same cargo targets, so nothing here depends on
`just`:

Your `after/ftplugin/rust.lua` maps, all backed by `cargo test` through
neotest and rustaceanvim:

| key | does |
|---|---|
| `<leader>xt` | test nearest (works in `main.rs` and `tests.rs`) |
| `<leader>xT` | test the current file |
| `<leader>xa` | all tests of the package |
| `<leader>xw` | toggle test-on-save for the buffer |
| `<leader>xs` / `<leader>xo` | test summary tree / output of the test under the cursor |
| `<leader>xr` | run the runnable under the cursor (`main`, or a single test) |
| `<leader>xc` | open `Cargo.toml` |

Details: `<leader>xh` in a Rust buffer.

## Templates

`../.scripts/rust/templates/<name>/` holds the files `new` copies, keeping their names:
`main.rs` becomes `<dir>/main.rs`. Two placeholders are substituted in every
file: `{{path}}` (exercise dir, e.g. `algorithms/two_sum`) and `{{name}}` (its
last segment, e.g. `two_sum`). A template must ship a `main.rs`; that file
becomes the binary's root.

## Layout

```
rust/
├── justfile                    # new / templates / prune / test / add / ae / am
├── Cargo.toml
├── mise.toml
└── src/lib.rs                  # placeholder so the package parses with zero exercises
```

The scripts live outside the crate, in `../.scripts/rust/` (uv single-file
Python): `lib.py` (paths + rendering), `new.py`, `prune.py`, `templates.py`,
`add.py`, `test.py`, `chrome_cookies.py`, `algoexpert.py`, `algomonster.py`, and
`templates/<name>/` with the files `new` copies.

## Housekeeping

A `[[bin]]` whose file was renamed or deleted breaks every cargo command for the
package. `new` and `add` run the prune step first (also `just
prune`), which drops those dead entries.
