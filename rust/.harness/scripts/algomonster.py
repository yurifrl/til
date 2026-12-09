#!/usr/bin/env python3
"""Copy a live AlgoMonster problem into rust/algomonster/, and mirror their
Rust templates.

Usage: algomonster.py <id|url> [--force]    rust/algomonster/<id>/{main.rs,tests.rs}
       algomonster.py templates             rust/algomonster/templates/<id>.rs

<id> is the article id, e.g. "two_sum", or any URL containing
https://algo.monster/problems/<id>.

The page is fetched over plain HTTP with the auth cookies decrypted from the
Chrome profile (see chrome-cookies.py): /api/article?id=<id> returns the whole
article as JSON to a paying session and 403 without one.

Only the question is copied: the prompt, the examples, and the site's own Rust
starter code with its empty body. The explanation and solution blocks that come
after the ide block are never written, so the exercise stays unsolved.
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.dirname(SCRIPTS)
ROOT = os.path.dirname(HARNESS)

BASE = "https://algo.monster/problems/"
API = "https://algo.monster/api/article?id="
TEMPLATES_URL = "https://algo.monster/templates"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"


def die(msg):
    print(msg, file=sys.stderr)
    raise SystemExit(1)


def cookies():
    spec = importlib.util.spec_from_file_location(
        "chrome_cookies", os.path.join(SCRIPTS, "chrome-cookies.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    jar = mod.dump("algo.monster")
    if not jar:
        die("no algo.monster cookies in the Chrome profile: log in at "
            "https://algo.monster in Chrome first")
    return "; ".join(f"{c['name']}={c['value']}" for c in jar)


def http(url, cookie):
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


def slug_of(arg):
    arg = arg.strip()
    if "/" in arg:
        path = urllib.parse.urlparse(arg).path if "://" in arg else arg
        arg = path.rstrip("/").rsplit("/", 1)[-1]
    arg = arg.removesuffix(".rs")
    if not arg:
        die("empty problem id")
    return arg


def comments(text, prefix="// "):
    return "\n".join((prefix + line).rstrip() for line in text.splitlines())


def prompt_of(content):
    """Markdown blocks before the ide block: the question itself."""
    out = []
    for block in content:
        kind = block.get("kind")
        if kind == "ide":
            break
        if kind == "markdown" and block.get("data"):
            out.append(block["data"].strip())
    return "\n\n".join(out)


def ide_of(content):
    return next((b for b in content if b.get("kind") == "ide"), None)


def examples_of(content, ide):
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


def render_main(art, sid):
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


def render_tests(art, sid):
    content = art.get("content") or []
    examples = examples_of(content, ide_of(content))
    return f"""use super::*;

// Examples
{comments(examples or '(none on the page)', '//   ')}

#[test]
fn sample_case() {{
    todo!()
}}
"""


def write_problem(sid, force):
    target = os.path.join(ROOT, "algomonster", sid)
    if os.path.isdir(target) and not force:
        die(f"exists: algomonster/{sid}/ (pass --force to replace it)")

    cookie = cookies()
    art = json.loads(http(API + sid, cookie))["article"]
    if not art.get("content"):
        die(f"{sid}: the article came back empty (not the prompt of a question?)")

    if os.path.isdir(target):
        shutil.rmtree(target)
    subprocess.run(
        [os.path.join(SCRIPTS, "new.sh"), f"algomonster/{sid}", "algomonster"],
        cwd=ROOT, env={**os.environ, "TIL_CALLER": ROOT},
        check=True, capture_output=True, text=True,
    )
    with open(os.path.join(target, "main.rs"), "w") as f:
        f.write(render_main(art, sid))
    with open(os.path.join(target, "tests.rs"), "w") as f:
        f.write(render_tests(art, sid))

    ide = ide_of(art.get("content") or [])
    starter = bool(((ide or {}).get("starterCode") or {}).get("rust"))
    print(f"{art.get('title', sid)}  ->  algomonster/{sid}/")
    print(f"  url: {BASE}{sid}")
    print(f"  rust starter: {'copied' if starter else 'not on the page'}")
    print(f"  cargo run --bin algomonster_{sid}")


def write_templates():
    cookie = cookies()
    page = http(TEMPLATES_URL, cookie)
    match = re.search(
        r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',
        page, re.S)
    if not match:
        die("no __NEXT_DATA__ on the templates page; the site changed shape")
    templates = json.loads(match.group(1))["props"]["pageProps"]["templates"]

    out = os.path.join(ROOT, "algomonster", "templates")
    os.makedirs(out, exist_ok=True)
    written, fallback = 0, []
    for tpl in templates:
        code = tpl.get("code") or {}
        name = tpl.get("name", tpl["id"])
        head = f"""//! AlgoMonster template — {name}
//! https://algo.monster/templates (choose "{name}"{', then Rust' if code.get('rust') else ''})
//!
//! Reference copy, not a cargo target: nothing here is compiled.
"""
        if code.get("rust"):
            body = head + "\n" + code["rust"].rstrip() + "\n"
        else:
            lang = next(iter(code), None)
            if lang is None:
                continue
            snippet = "\n".join(
                ("// " + line).rstrip() for line in code[lang].rstrip().splitlines())
            body = (head + f"//\n// The site has no Rust version of this template; "
                    f"its {lang} version follows.\n\n// --- {lang} ---\n"
                    + snippet + "\n")
            fallback.append(f"{tpl['id']} ({lang})")
        with open(os.path.join(out, f"{tpl['id']}.rs"), "w") as f:
            f.write(body)
        written += 1

    print(f"{written} templates  ->  algomonster/templates/")
    if fallback:
        print(f"  no Rust on the site, kept the other language as comments: "
              f"{', '.join(fallback)}", file=sys.stderr)


def main():
    raw = [a for a in sys.argv[1:] if a]
    force = any(a in ("--force", "force") for a in raw)
    argv = [a for a in raw if a not in ("--force", "force")]
    if len(argv) != 1:
        die(__doc__.strip().splitlines()[2])
    if argv[0] == "templates":
        write_templates()
        return 0
    write_problem(slug_of(argv[0]), force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
