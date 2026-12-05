#!/usr/bin/env bash
# List templates; "default" is used when none is named on `new`.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

found=0
for d in "$templates_dir"/*/; do
    [[ -d "$d" ]] || continue
    b="${d%/}"
    echo "${b##*/}"
    found=1
done
if [[ "$found" == 0 ]]; then
    die "no templates in $templates_dir"
fi
