#!/usr/bin/env bash
# Test one file, or everything when no path is given.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

p=""
if [[ -n "${1:-}" ]]; then
    p="$(resolve "$1")"
fi

"$scripts_dir/prune.sh"
cd "$root"
if [[ -z "$p" ]]; then
    exec cargo test --quiet
fi
exec cargo test --quiet --bin "$(bin_name "$p")"
