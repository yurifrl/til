#!/usr/bin/env bash
# List code templates; "default" is used when none is named on `new`.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

found=0
for f in "$root"/templates/*.rs; do
    [[ -e "$f" ]] || continue
    b="${f##*/}"
    b="${b%.rs}"
    if [[ "$b" == *_test ]]; then
        continue
    fi
    echo "$b"
    found=1
done
if [[ "$found" == 0 ]]; then
    die "no templates in $root/templates"
fi
