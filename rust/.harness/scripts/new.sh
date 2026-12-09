#!/usr/bin/env bash
# Create <dir>/ from .harness/templates/<template>/, which must hold a main.rs.
# The path is relative to the caller's directory and must stay inside rust/.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

name="${1:-}"
tpl="${2:-default}"
[[ -n "$name" ]] || die "usage: $(basename "$0") <path> [template]"

name="${name%.rs}"

case "$name" in
    /*) die "name must be relative to rust/: $name" ;;
esac
case "/$name/" in
    */../*) die "name must not contain '..': $name" ;;
esac
case "$name" in
    *[!A-Za-z0-9_./-]*) die "invalid characters in name: $name" ;;
esac
case "$tpl" in
    "" | *[!A-Za-z0-9_.-]*) die "invalid template name: $tpl" ;;
esac

dir="$(resolve "$name")"
base="${dir##*/}"
bin="$(bin_name "$dir")"
main="$dir/main.rs"

tpl_dir="$templates_dir/$tpl"
if [[ ! -f "$tpl_dir/main.rs" ]]; then
    echo "unknown template: $tpl (no main.rs in $tpl_dir)" >&2
    echo "available:" >&2
    "$scripts_dir/templates.sh" >&2 || true
    exit 1
fi

"$scripts_dir/prune.sh"

cd "$root"
if [[ -e "$dir" ]]; then
    die "exists: $dir/"
fi
if grep -Fqx "path = \"$main\"" Cargo.toml; then
    die "already registered: $main"
fi
if grep -Fqx "name = \"$bin\"" Cargo.toml; then
    die "bin name collision: $bin"
fi

# Build the directory aside, then move it in, so a failure leaves nothing behind.
stage="$dir.stage.$$"
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage"
for t in "$tpl_dir"/*; do
    [[ -f "$t" ]] || continue
    render "$t" "$stage/${t##*/}" "$dir" "$base" "${base//-/_}"
done

if [[ ! -f "$tpl_dir/tests.rs" ]] && grep -Fq "mod tests;" "$tpl_dir/main.rs"; then
    echo "warning: $tpl/main.rs declares 'mod tests;' but the template has no tests.rs" >&2
    echo "         cargo test will fail until you add $dir/tests.rs" >&2
fi

mkdir -p "$(dirname "$dir")"
mv "$stage" "$dir"
trap - EXIT

printf '\n[[bin]]\nname = "%s"\npath = "%s"\n' "$bin" "$main" >> Cargo.toml
printf 'created %s/ from %s\n' "$dir" "$tpl_dir"
ls "$dir" | sed 's/^/  /'
