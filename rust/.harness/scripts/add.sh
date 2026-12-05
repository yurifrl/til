#!/usr/bin/env bash
# Add a crate dependency: ./scripts/add.sh rand
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

[[ -n "${1:-}" ]] || die "usage: $(basename "$0") <crate>"

"$scripts_dir/prune.sh"
cd "$root"
exec cargo add "$@"
