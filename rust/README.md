# Rust

Playground. One file per exercise, each file is its own binary.

## Setup

```sh
mise install
mise run deps
```

## New file

```sh
just new algorithms/two_sum   # -> algorithms/two_sum.rs
just new two_sum              # from rust/algorithms -> algorithms/two_sum.rs
```

The file starts with `main`, a `solve` stub and a `#[cfg(test)]` module.

## Run and test

```sh
just run algorithms/two_sum
just test algorithms/two_sum
just test                     # every file
```

## Dependencies

```sh
just add rand
```
