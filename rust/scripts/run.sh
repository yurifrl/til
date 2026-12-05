#!/usr/bin/env bash
# Run one file.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

[[ -n "${1:-}" ]] || die "usage: $(basename "$0") <path>"
p="$(resolve "$1")"

"$scripts_dir/prune.sh"
cd "$root"
exec cargo run --quiet --bin "$(bin_name "$p")"
