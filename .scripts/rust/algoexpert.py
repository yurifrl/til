#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Create rust/algoexpert/<slug>/ from a live AlgoExpert question.

usage: algoexpert.py <slug|url> [--force]

<slug> is "sorted-squared-array" or any URL containing
https://www.algoexpert.io/questions/<slug>.

The question is fetched through the logged-in Chrome session: the auth cookies
are decrypted from the Chrome profile (see chrome_cookies.py) and loaded into a
throwaway agent-browser session, which is cleared and closed afterwards. The
rendered directory holds:

  main.rs   the prompt, sample input/output and complexity as comments, plus the
            signature translated from the site's Go stub and a todo!() body
  tests.rs  the sample case as a todo!() placeholder and every official test
            case's input as comments (the page never shows expected output)

The exercise logic itself is never written: only the interface and the data.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chrome_cookies
from lib import ROOT, die, new_exercise

SESSION = "algoexpert"
BASE = "https://www.algoexpert.io/questions/"

# Go types the site's stubs use -> Rust parameter and return types.
PARAMS = {
    "int": "i32",
    "int32": "i32",
    "int64": "i64",
    "float64": "f64",
    "bool": "bool",
    "string": "&str",
    "[]int": "&[i32]",
    "[]int32": "&[i32]",
    "[]int64": "&[i64]",
    "[]float64": "&[f64]",
    "[]string": "&[&str]",
    "[]bool": "&[bool]",
    "[][]int": "&[Vec<i32>]",
    "[][]string": "&[Vec<String>]",
    "[]interface{}": "&[i32]",
}
RETURNS = {
    "int": "i32",
    "int32": "i32",
    "int64": "i64",
    "float64": "f64",
    "bool": "bool",
    "string": "String",
    "[]int": "Vec<i32>",
    "[]int32": "Vec<i32>",
    "[]int64": "Vec<i64>",
    "[]float64": "Vec<f64>",
    "[]string": "Vec<String>",
    "[]bool": "Vec<bool>",
    "[][]int": "Vec<Vec<i32>>",
    "[][]string": "Vec<Vec<String>>",
}


def slug_of(arg: str) -> str:
    arg = arg.strip()
    m = re.search(r"/questions/([A-Za-z0-9][A-Za-z0-9-]*)", arg)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", arg):
        return arg
    die(f"not a question slug or url: {arg}")


def ab(*args: str, check: bool = True) -> str:
    out = subprocess.run(
        ["agent-browser", "--session", SESSION, *args],
        capture_output=True, text=True,
    )
    if check and out.returncode != 0:
        die(f"agent-browser {' '.join(args)} failed:\n{out.stderr or out.stdout}")
    return out.stdout


def page_text(url: str) -> str:
    cookies = chrome_cookies.dump("algoexpert.io")
    auth = [c for c in cookies if not c["name"].startswith("_")]
    if not auth:
        die("no algoexpert cookies in the Chrome profile; log in at "
            "https://www.algoexpert.io in Chrome first")
    for c in auth:
        ab("cookies", "set", c["name"], c["value"],
           "--url", "https://www.algoexpert.io", check=False)
    try:
        ab("open", url, check=False)
        text = ""
        for _ in range(12):
            time.sleep(1.5)
            try:
                text = json.loads(ab("eval", "document.body.innerText", check=False))
            except json.JSONDecodeError:
                text = ""
            if isinstance(text, str) and ("Sample Input" in text
                                          or "Purchase AlgoExpert" in text):
                break
        return text if isinstance(text, str) else ""
    finally:
        ab("cookies", "clear", check=False)
        ab("close", check=False)


def block(lines: list[str], start: int, stops: set[str]) -> str:
    """Lines after [start] up to the first of [stops]; blank-run separated."""
    out, started = [], False
    for line in lines[start:]:
        if line in stops:
            break
        if line:
            started = True
        if started:
            out.append(line)
    return "\n".join(out).strip()


def parse(text: str) -> dict:
    lines = [line.rstrip() for line in text.splitlines()]
    i = 0
    if "Successful Submissions:" in lines:
        i = lines.index("Successful Submissions:") + 1
    while i < len(lines) and (not lines[i] or re.fullmatch(r"[\d,]+\+", lines[i])):
        i += 1
    if i >= len(lines):
        die("could not find the question title in the page")
    title, start = lines[i], i + 1

    prompt = block(lines, start, {"Sample Input", "Hints"})
    sample_in = block(lines, lines.index("Sample Input") + 1, {"Sample Output"})
    sample_out = block(lines, lines.index("Sample Output") + 1,
                       {"Hints", "Optimal Space & Time Complexity", "Tests"})
    complexity = ""
    if "Optimal Space & Time Complexity" in lines:
        complexity = block(lines,
                           lines.index("Optimal Space & Time Complexity") + 1,
                           {"Tests"})

    cases = []
    if "Tests" in lines and "Your Solutions" in lines:
        tail = "\n".join(lines[lines.index("Tests") + 1:lines.index("Your Solutions")])
        depth, buf = 0, []
        for ch in tail:
            if ch == "{":
                depth += 1
            if depth:
                buf.append(ch)
            if ch == "}":
                depth -= 1
                if depth == 0:
                    cases.append("".join(buf).strip())
                    buf = []

    sig = re.search(r"func\s+(\w+)\s*\(([^)]*)\)\s+([^{\n]+)", text)
    name = sig.group(1) if sig else title.replace(" ", "")
    snake = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()

    params, ret = [], "()"
    if sig:
        for a in [p.strip() for p in sig.group(2).split(",") if p.strip()]:
            parts = a.split()
            if len(parts) == 1:
                params.append((f"arg{len(params)}", PARAMS.get(parts[0], "&[i32]")))
            else:
                params.append((parts[0], PARAMS.get(" ".join(parts[1:]), "&[i32]")))
        ret = RETURNS.get(sig.group(3).strip(), "Vec<i32>")
    return {
        "title": title, "prompt": prompt, "sample_in": sample_in,
        "sample_out": sample_out, "complexity": complexity,
        "cases": cases, "fn": snake, "params": params, "ret": ret,
    }


def literal(obj, rust_type: str) -> str:
    if isinstance(obj, str):
        raw = obj.strip()
        if raw.startswith("[") or raw.startswith('"') or raw.startswith("{"):
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                pass
        else:
            obj = ["", raw][int(re.fullmatch(r"-?\d+", raw) is not None)]

    if rust_type.startswith("&[Vec<"):
        inner = ", ".join(f"vec![{', '.join(map(str, row))}]" for row in obj)
        return f"&[{inner}]"
    if rust_type.startswith("&["):
        if obj and isinstance(obj[0], str):
            return "&[" + ", ".join(f'"{v}"' for v in obj) + "]"
        return "&[" + ", ".join(str(v) for v in obj) + "]"
    if rust_type in ("String", "&str"):
        return f'"{obj}"'
    if rust_type == "bool":
        return "true" if obj else "false"
    return str(obj)


def sample_args(data: dict) -> list[str]:
    pairs = re.findall(
        r"(\w+)\s*=\s*(\[[^\]]*\]|\"[^\"]*\"|-?[\d.]+|true|false)", data["sample_in"])
    types = dict(data["params"])
    return [literal(raw, types.get(name, "&[i32]")) for name, raw in pairs]


def render_main(data: dict, slug: str) -> str:
    params = ", ".join(f"{n}: {t}" for n, t in data["params"]) or "input: &[i32]"
    ret = data["ret"]
    sig = f"fn {data['fn']}({params}) -> {ret}"
    args = sample_args(data)
    call = f"{data['fn']}({', '.join(args)})" if args else f"{data['fn']}()"
    show = "{}" if ret == "()" else "{:?}"
    prompt = "\n".join(f"// {l}".rstrip() for l in data["prompt"].splitlines())
    sample_in = "\n".join(f"// {l}".rstrip() for l in data["sample_in"].splitlines())
    sample_out = "\n".join(f"// {l}".rstrip() for l in data["sample_out"].splitlines())
    return f"""//! AlgoExpert — {slug}
//! https://www.algoexpert.io/questions/{slug}
//!
//! run:  cargo run --bin algoexpert_{slug}
//! test: cargo test --bin algoexpert_{slug}

// # Prompt
//
{prompt}

// # Sample Input
//
{sample_in}

// # Sample Output
//
{sample_out}

// # Optimal Space & Time Complexity
//
// {data['complexity']}

fn main() {{
    println!("{show}", {call});
}}

{sig} {{
    todo!()
}}

#[cfg(test)]
mod tests;
"""


def render_tests(data: dict) -> str:
    cases = []
    for i, case in enumerate(data["cases"], 1):
        body = "\n".join(f"//   {l}" for l in case.splitlines())
        cases.append(f"// Test Case {i}\n{body}")
    listed = "\n//\n".join(cases) if cases else "// (none parsed)"
    sample_in = "\n".join(f"//   {l}".rstrip() for l in data["sample_in"].splitlines())
    sample_out = "\n".join(f"//   {l}".rstrip() for l in data["sample_out"].splitlines())
    return f"""use super::*;

// Sample Input
{sample_in}
// Sample Output
{sample_out}
#[test]
fn sample_case() {{
    todo!()
}}

// Every official test case, inputs only (the page never shows the expected
// output). Turn one into a #[test] the same way as the sample.
//
{listed}
"""


def write_exercise(slug: str, force: bool) -> int:
    url = BASE + slug
    target = ROOT / "algoexpert" / slug

    if target.is_dir() and not force:
        die(f"exists: algoexpert/{slug}/ (pass --force to replace it)")

    print(f"fetching {url} with the Chrome session", file=sys.stderr)
    text = page_text(url)
    if "Purchase AlgoExpert" in text:
        die(
            "paywalled: Chrome has no valid AlgoExpert entitlement cookie.\n"
            "  the page renders only when both defaultToken and token2 are present;\n"
            "  open https://www.algoexpert.io in Chrome, confirm a question loads, then rerun."
        )
    if "Sample Input" not in text:
        die("page never rendered the question; check the slug and the session")
    data = parse(text)

    if target.is_dir():
        shutil.rmtree(target)
    new_exercise(f"algoexpert/{slug}", "algoexpert")
    (target / "main.rs").write_text(render_main(data, slug))
    (target / "tests.rs").write_text(render_tests(data))

    signature = ", ".join(f"{n}: {t}" for n, t in data["params"])
    print(f"{data['title']}  ->  algoexpert/{slug}/")
    print(f"  signature: fn {data['fn']}({signature}) -> {data['ret']}")
    print(f"  test cases: {len(data['cases'])}")
    print(f"  cargo run --bin algoexpert_{slug}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("question", help="slug or full question URL")
    parser.add_argument("--force", action="store_true",
                        help="replace an existing exercise directory")
    args = parser.parse_args()
    return write_exercise(slug_of(args.question), args.force)


if __name__ == "__main__":
    sys.exit(main())
