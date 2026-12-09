---
name: practice-rust
description: Copy a live practice question (AlgoExpert or AlgoMonster) into a Rust exercise in this repo using Yuri's own Chrome login, and mirror the AlgoMonster Rust templates. Use when Yuri names a question — an AlgoExpert slug like two-number-sum, an AlgoMonster id like two_sum, or either full URL — and wants the prompt, examples, signature and starter code dumped into rust/<site>/<id>/main.rs + tests.rs so he can solve it in Rust. Fetches, parses and scaffolds only — never writes the solution.
category: Development
tags: [algoexpert, algomonster, rust, scaffolding]
---

# Practice question → Rust exercise

Two sites, two commands, same shape of output: `main.rs` with the copied
question, `tests.rs` with a `todo!()` test.

```bash
cd rust
just ae sorted-squared-array        # AlgoExpert: rust/algoexpert/<slug>/
just am two_sum                     # AlgoMonster: rust/algomonster/<id>/
just ae https://www.algoexpert.io/questions/two-number-sum   # URL form, either site
just am two_sum force               # replace an existing dir
```

The scripts only create exercise files (`main.rs` + `tests.rs`). Nothing in this
harness writes to the Obsidian vault: the template notes there were a one-off,
not a generator target.

Both register a `[[bin]]`, so afterwards:

```bash
cargo run  --bin algoexpert_sorted-squared-array
cargo test --bin algomonster_two_sum
just test two_sum                   # by name, from the rust/ dir
just test two_sum sample_case       # one #[test]
```

## What each site yields

| | AlgoExpert | AlgoMonster |
| --- | --- | --- |
| prompt + examples | page text | markdown blocks before the `ide` block |
| signature | Go starter, translated to Rust types | the site's own Rust starter, copied verbatim |
| test cases | every official case as a comment (inputs only; expected outputs are never shown) | the `visualizer` presets + the stdin sample |
| complexity | the site's line, as a comment | — |
| solution | never | never: blocks after `ide` (the solution `code` blocks) are dropped |

The `ide` block's `solutionCode` is ignored on purpose; so is everything after
the starter. Only question material is written.

## Hard rule

This is a study repo. The generated `todo!()` body and test stay exactly as
generated: do not solve the exercise, do not fill the body, do not turn the
placeholder test into a real assertion.

## How it uses the session

Nothing is logged in twice — the cookies are decrypted from Yuri's Chrome profile.
`chrome-cookies.py <domain> [profile]` copies `.../Chrome/<profile>/Cookies`
(plus `-wal`/`-shm`/`-journal`, so an open transaction is not read half-applied)
to a temp dir and decrypts `encrypted_value`:
`key = PBKDF2-HMAC-SHA1(Keychain "Chrome Safe Storage", b"saltysalt", 1003, 16)`,
`AES-128-CBC`, `iv = " " * 16`, dropping the `v10`/`v11` prefix and, on newer
Chrome, the leading `sha256(host_key)`. Tokens are never printed and never
written outside temp files removed on exit.

- **AlgoExpert** — needs both `www.algoexpert.io` cookies, `defaultToken` **and**
  `token2`; either alone renders *"Purchase AlgoExpert to access this question."*
  The cookies go into a dedicated `agent-browser` session, the question URL is
  opened, `document.body.innerText` is read, then the browser is closed.
- **AlgoMonster** — plain HTTP, no browser: `GET /api/article?id=<id>` with the
  whole cookie jar returns the article JSON (403 without it). The site's own
  browser UI still shows the paywalled "preview" because it wants Firebase
  claims client-side, but the API does not.

## Failure modes

| Symptom | Cause / fix |
| --- | --- |
| `paywalled: Chrome has no valid AlgoExpert entitlement cookie.` | `token2` gone or expired — open `https://www.algoexpert.io` in Chrome, confirm a question loads (that re-issues it), rerun |
| `forbidden: the algo.monster cookies in Chrome are stale or not logged in.` | open `https://algo.monster` in Chrome, confirm a problem loads, rerun |
| `no such article` / `no such exercise` | wrong id; AlgoMonster slugs use underscores (`two_sum`, not `two-sum`) |
| `could not find the question title in the page` | AlgoExpert layout changed — inspect `document.body.innerText` |
| cookie script prints `[]` | wrong profile name; the script lists what it found |
| whole package test stops after one bin | plain `cargo test` fail-fasts; `just test <name>` targets one bin |

## Layout

```
.scripts/rust/lib.py                    paths, template rendering, prune, cargo
.scripts/rust/algoexpert.py             AlgoExpert: browser fetch + parse + render
.scripts/rust/algomonster.py            AlgoMonster: API fetch + parse + render
.scripts/rust/chrome_cookies.py         Chrome cookie decrypter, imported by both
.scripts/rust/templates/algoexpert/     templates the renderers fill
.scripts/rust/templates/algomonster/
.scripts/rust/aoc_{day,puzzle,start,submit}.py  Advent of Code 2026 tools
rust/justfile                           `just ae` / `just am`
aoc/2026/rust/justfile                  `just start` / `test` / `solve` / `submit` / `read`
```

Every script is a uv single-file Python script
(`#!/usr/bin/env -S uv run --quiet --script`, PEP 723 header, no external
dependencies). `{{name}}` / `{{path}}` / `{{snake}}` substitution and `[[bin]]`
registration are handled by `.scripts/rust/lib.py` — reuse them instead of
writing another scaffold path.
