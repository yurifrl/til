#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Copy a live AlgoMonster problem into rust/algomonster/<id>/{main.rs,tests.rs}.

usage: algomonster.py <id|url> [--force]

<id> is the article id, e.g. "two_sum", or any URL containing
https://algo.monster/problems/<id>.

The page is fetched over plain HTTP with the auth cookies decrypted from the
Chrome profile (see chrome_cookies.py): /api/article?id=<id> returns the whole
article as JSON to a paying session and 403 without one.

Only the question is copied: the prompt, the examples, and the site's own Rust
starter code with its empty body. The explanation and solution blocks that come
after the ide block are never written, so the exercise stays unsolved.
"""
import argparse
import json
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chrome_cookies
from lib import ROOT, die, new_exercise

BASE = "https://algo.monster/problems/"
API = "https://algo.monster/api/article?id="
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"


def cookie_header() -> str:
    jar = chrome_cookies.dump("algo.monster")
    if not jar:
        die("no algo.monster cookies in the Chrome profile: log in at "
            "https://algo.monster in Chrome first")
    return "; ".join(f"{c['name']}={c['value']}" for c in jar)


def http(url: str, cookie: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Cookie": cookie})
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            return res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code == 403:
            die("forbidden: the algo.monster cookies in Chrome are stale or not "
                "logged in.\n  open https://algo.monster in Chrome, confirm a "
                "problem loads, then rerun.")
        if e.code == 404:
            die(f"no such article: {url}")
        die(f"{url} -> HTTP {e.code}")
    except urllib.error.URLError as e:
        die(f"{url} -> {e.reason}")


def slug_of(arg: str) -> str:
    arg = arg.strip()
    if "/" in arg:
        path = urllib.parse.urlparse(arg).path if "://" in arg else arg
        arg = path.rstrip("/").rsplit("/", 1)[-1]
    arg = arg.removesuffix(".rs")
    if not arg:
        die("empty problem id")
    return arg


def comments(text: str, prefix: str = "// ") -> str:
    return "\n".join((prefix + line).rstrip() for line in text.splitlines())


def prompt_of(content: list[dict]) -> str:
    """Markdown blocks before the ide block: the question itself."""
    out = []
    for block in content:
        kind = block.get("kind")
        if kind == "ide":
            break
        if kind == "markdown" and block.get("data"):
            out.append(block["data"].strip())
    return "\n\n".join(out)


def ide_of(content: list[dict]) -> dict | None:
    return next((b for b in content if b.get("kind") == "ide"), None)


def examples_of(content: list[dict], ide: dict | None) -> str:
    out = []
    for block in content:
        if block.get("kind") != "visualizer":
            continue
        for preset in block.get("config", {}).get("presets", []):
            args = ", ".join(f"{k} = {v}" for k, v in preset.get("inputs", {}).items())
            out.append(f"{preset.get('label', 'Example')}: {args}")
    stdin = (ide or {}).get("defaultTest")
    if stdin:
        out.append("stdin sample:\n" + "\n".join(
            f"  {line}" for line in stdin.rstrip("\n").splitlines()))
    return "\n".join(out)


def render_main(art: dict, sid: str) -> str:
    content = art.get("content") or []
    ide = ide_of(content)
    starter = ((ide or {}).get("starterCode") or {}).get("rust") or ""
    examples = examples_of(content, ide)
    prompt = prompt_of(content) or art.get("description") or ""
    langs = sorted(((ide or {}).get("starterCode") or {}))
    if starter:
        code = starter.rstrip("\n")
        note = "// # Starter code (the build target; body left as AlgoMonster ships it)"
    else:
        code = 'fn main() {\n    todo!("AlgoMonster has no Rust starter for this question")\n}'
        note = ("// # No Rust starter on the page\n"
                f"// AlgoMonster offers: {', '.join(langs) or 'none'}. Take the signature\n"
                "// from one of those and write it in Rust yourself.")
    return f"""//! AlgoMonster — {sid}
//! https://algo.monster/problems/{sid}
//!
//! run:  cargo run --bin algomonster_{sid}
//! test: cargo test --bin algomonster_{sid}

// # {art.get('title', sid)}
//
{comments(prompt)}

// # Examples
//
{comments(examples or '(none on the page)')}

{note}
//
{code}

#[cfg(test)]
mod tests;
"""


def render_tests(art: dict) -> str:
    examples = examples_of(art.get("content") or [], ide_of(art.get("content") or []))
    return f"""use super::*;

// Examples
{comments(examples or '(none on the page)', '//   ')}

#[test]
fn sample_case() {{
    todo!()
}}
"""


def write_problem(sid: str, force: bool) -> int:
    target = ROOT / "algomonster" / sid
    if target.is_dir() and not force:
        die(f"exists: algomonster/{sid}/ (pass --force to replace it)")

    art = json.loads(http(API + sid, cookie_header()))["article"]
    if not art.get("content"):
        die(f"{sid}: the article came back empty (not the prompt of a question?)")

    if target.is_dir():
        shutil.rmtree(target)
    new_exercise(f"algomonster/{sid}", "algomonster")
    (target / "main.rs").write_text(render_main(art, sid))
    (target / "tests.rs").write_text(render_tests(art))

    ide = ide_of(art.get("content") or [])
    starter = bool(((ide or {}).get("starterCode") or {}).get("rust"))
    print(f"{art.get('title', sid)}  ->  algomonster/{sid}/")
    print(f"  url: {BASE}{sid}")
    print(f"  rust starter: {'copied' if starter else 'not on the page'}")
    print(f"  cargo run --bin algomonster_{sid}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("problem", help="article id or full problem URL")
    parser.add_argument("--force", action="store_true",
                        help="replace an existing exercise directory")
    args = parser.parse_args()
    return write_problem(slug_of(args.problem), args.force)


if __name__ == "__main__":
    sys.exit(main())
