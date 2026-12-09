"""Shared plumbing for the Rust exercise harness.

Imported by the scripts in this directory, never run on its own. Every path is
absolute so the scripts work from any cwd: `just` runs recipes inside rust/,
and the scripts can also be called by hand from a subdirectory.

Layout this module assumes:

    til/.scripts/rust/            these scripts
    til/.scripts/rust/templates/  what `new` copies
    til/rust/                     the cargo package they write into
    til/aoc/2026/rust/            the Advent of Code package (the aoc_* scripts)
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "rust"
TEMPLATES = HERE / "templates"
CARGO = ROOT / "Cargo.toml"
AOC = HERE.parents[1] / "aoc" / "2026" / "rust"


def die(msg: str) -> None:
    print(msg, file=sys.stderr)
    raise SystemExit(1)


def caller() -> Path:
    """Directory `just` was invoked from (TIL_CALLER), else the cwd."""
    return Path(os.environ.get("TIL_CALLER") or os.getcwd()).resolve()


def subdir() -> str:
    """The caller's directory relative to rust/, or "" at the root / outside."""
    try:
        rel = caller().relative_to(ROOT)
    except ValueError:
        return ""
    return "" if rel == Path(".") else str(rel)


def resolve(name: str, root_relative: bool = False) -> str:
    """Join the caller's subdir with <name> and strip a trailing .rs."""
    sub = "" if root_relative else subdir()
    path = f"{sub}/{name}" if sub else name
    return path.removesuffix(".rs")


def bin_name(path: str) -> str:
    """Cargo target name for an exercise path: algoexpert/two-sum."""
    return path.replace("/", "_")


def render(text: str, path: str, name: str, snake: str) -> str:
    """Fill a template: {{path}} (dir in rust/), {{name}} (its base name),
    {{snake}} (that base name as a Rust identifier)."""
    return (text.replace("{{name}}", name)
                .replace("{{path}}", path)
                .replace("{{snake}}", snake))


def templates() -> list[str]:
    """Template directory names, "default" first."""
    found = sorted(p.name for p in TEMPLATES.iterdir() if p.is_dir())
    return sorted(found, key=lambda t: (t != "default", t))


def split_cargo() -> tuple[list[str], list[list[str]]]:
    """Cargo.toml as (lines before the first [[bin]], one line list per [[bin]])."""
    head: list[str] = []
    blocks: list[list[str]] = []
    for line in CARGO.read_text().splitlines():
        if line.strip() == "[[bin]]":
            blocks.append([line])
        elif blocks:
            blocks[-1].append(line)
        else:
            head.append(line)
    return head, blocks


def _fields(block: list[str]) -> dict[str, str]:
    """The name/path a [[bin]] block declares."""
    found = {}
    for line in block:
        m = re.match(r'\s*(name|path)\s*=\s*"(.*)"', line)
        if m:
            found[m.group(1)] = m.group(2)
    return found


def bin_entries() -> list[tuple[str, str]]:
    """(target name, source path) of every [[bin]] in Cargo.toml."""
    return [(f.get("name", ""), f.get("path", ""))
            for f in map(_fields, split_cargo()[1])]


def prune(quiet: bool = False) -> list[str]:
    """Drop [[bin]] entries whose file is gone: a dead entry breaks every
    cargo command, so both `new` and `add` prune before touching the package."""
    if not CARGO.exists():
        return []
    head, blocks = split_cargo()
    out = list(head)
    pruned: list[str] = []
    for block in blocks:
        path = _fields(block).get("path", "")
        if path and not (ROOT / path).exists():
            pruned.append(path)
        else:
            out.extend(block)

    if not pruned:
        return []
    if not quiet:
        for path in pruned:
            print(f"pruned: {path}", file=sys.stderr)
    CARGO.write_text("\n".join(out) + "\n")
    print("pruned dead [[bin]] entries")
    return pruned


def new_exercise(name: str, template: str = "default",
                 root_relative: bool = False) -> Path:
    """Create <dir>/ in rust/ from templates/<template>/ and register its
    [[bin]]. <name> is relative to the caller's directory unless
    root_relative is set."""
    name = name.removesuffix(".rs")
    if not name:
        die("usage: new.py <path> [template]")
    if name.startswith("/"):
        die(f"name must be relative to rust/: {name}")
    if ".." in name.split("/"):
        die(f"name must not contain '..': {name}")
    if not re.fullmatch(r"[A-Za-z0-9_./-]+", name):
        die(f"invalid characters in name: {name}")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", template):
        die(f"invalid template name: {template}")

    target = resolve(name, root_relative)
    base = target.rsplit("/", 1)[-1]
    bin = bin_name(target)
    main = f"{target}/main.rs"
    tpl = TEMPLATES / template
    if not (tpl / "main.rs").is_file():
        print(f"unknown template: {template} (no main.rs in {tpl})", file=sys.stderr)
        print("available:", file=sys.stderr)
        for t in templates():
            print(t, file=sys.stderr)
        raise SystemExit(1)

    prune()

    dest = ROOT / target
    if dest.exists():
        die(f"exists: {target}/")
    registered = CARGO.read_text().splitlines()
    if f'path = "{main}"' in registered:
        die(f"already registered: {main}")
    if f'name = "{bin}"' in registered:
        die(f"bin name collision: {bin}")

    # Build the directory aside and move it in, so a failure leaves nothing.
    stage = ROOT / f"{target}.stage.{os.getpid()}"
    try:
        stage.mkdir(parents=True)
        for src in sorted(tpl.iterdir()):
            if src.is_file():
                (stage / src.name).write_text(
                    render(src.read_text(), target, base, base.replace("-", "_")))
        if (not (tpl / "tests.rs").exists()
                and "mod tests;" in (tpl / "main.rs").read_text()):
            print(f"warning: {template}/main.rs declares 'mod tests;' but the "
                  f"template has no tests.rs", file=sys.stderr)
            print(f"         cargo test will fail until you add {target}/tests.rs",
                  file=sys.stderr)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(stage), str(dest))
    finally:
        shutil.rmtree(stage, ignore_errors=True)

    with CARGO.open("a") as f:
        f.write(f'\n[[bin]]\nname = "{bin}"\npath = "{main}"\n')
    print(f"created {target}/ from {tpl}")
    for p in sorted(dest.iterdir()):
        print(f"  {p.name}")
    return dest


def exec_cargo(*args: str) -> None:
    """Replace this process with cargo, so a test run keeps its exit code."""
    os.execvp("cargo", ["cargo", *args])


def run(*cmd: str, cwd: Path | None = None, capture: bool = False,
        check: bool = True) -> str:
    """Run a command to completion; return its stdout when capture is set."""
    done = subprocess.run(cmd, cwd=cwd, check=check, text=True,
                          stdout=subprocess.PIPE if capture else None)
    return done.stdout or ""
