#!/usr/bin/env bash
# Drop [[bin]] entries whose file is gone (a dead entry breaks every cargo command).
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

cd "$root"
[[ -f Cargo.toml ]] || exit 0

tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
awk '
  function flush(   dead) {
    if (n == 0) return
    dead = 0
    if (bpath != "") {
      if (system("test -e \"" bpath "\"") != 0) dead = 1
    }
    if (dead) {
      print "pruned: " bpath > "/dev/stderr"
    } else {
      for (i = 0; i < n; i++) print buf[i]
    }
    n = 0; bpath = ""
  }
  /^\[\[bin\]\]$/ { flush(); buf[n++] = $0; next }
  {
    if (n > 0) buf[n++] = $0
    else print
  }
  /^[ \t]*path[ \t]*=/ {
    p = $0; sub(/^[^"]*"/, "", p); sub(/".*$/, "", p); bpath = p
  }
  END { flush() }
' Cargo.toml > "$tmp"

printf '%s\n' "$(cat "$tmp")" > "$tmp"
if cmp -s "$tmp" Cargo.toml; then
    exit 0
fi
mv "$tmp" Cargo.toml
echo "pruned dead [[bin]] entries"
