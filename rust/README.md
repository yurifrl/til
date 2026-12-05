# Rust

Playground. One file per exercise, each file is its own binary, and its tests
live beside it in `<name>_test.rs`.

## Setup

```sh
mise install
mise run deps
```

## New file

```sh
just new algorithms/two_sum            # + algorithms/two_sum_test.rs
just new algorithms/two_sum aoc        # from templates/aoc.rs
just new two_sum                       # from rust/algorithms -> algorithms/two_sum.rs
just templates                         # list templates
```

The path is relative to the directory you run it from and must stay inside
`rust/`. `just new` refuses a name containing `..`, a path that already exists, a
name whose `<name>_test.rs` exists, and a bin name that is already taken.

## Run and test

```sh
just run algorithms/two_sum
just test algorithms/two_sum
just test                              # every file
```

`just run` never compiles the test file; `just test` does.

## Templates

A template is `templates/<name>.rs`, its tests `templates/<name>_test.rs`. When
`new` runs, `{{path}}` becomes the exercise path without `.rs` and `{{name}}`
becomes its last segment. A code template that loads a sidecar test file says so
with `#[cfg(test)] #[path = "{{name}}_test.rs"] mod tests;`.

A template without a `_test.rs` sibling still works — the file starts alone.

## Layout

```
rust/
├── justfile          # dispatch only, one line per command
├── scripts/
│   ├── lib.sh        # shared: root, caller dir, path join, placeholders
│   ├── new.sh
│   ├── prune.sh
│   ├── run.sh
│   ├── templates.sh
│   ├── test.sh
│   └── add.sh
├── templates/
│   ├── default.rs
│   └── default_test.rs
├── Cargo.toml
├── mise.toml
└── src/lib.rs        # placeholder so the package parses with zero exercises
```

## Dependencies

```sh
just add rand
```

## Housekeeping

A `[[bin]]` entry whose file was renamed or deleted breaks every cargo command
for the package. `new`, `run`, `test` and `add` run `scripts/prune.sh` first,
which drops those dead entries.
