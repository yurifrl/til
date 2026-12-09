#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""List the templates `just new` can copy.

Each template is a directory under .scripts/rust/templates/ holding the files
the new exercise gets, with {{path}}, {{name}} and {{snake}} placeholders that
`new` fills in.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib


def main() -> int:
    found = lib.templates()
    if not found:
        lib.die(f"no templates in {lib.TEMPLATES}")
    print("\n".join(found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
