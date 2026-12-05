#!/usr/bin/env bash
# Create <path>.rs plus its <name>_test.rs from templates/<template>.rs.
# Works from any subfolder: the path is relative to the caller's directory.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

name="${1:-}"
tpl="${2:-default}"
[[ -n "$name" ]] || die "usage: $(basename "$0") <path> [template]"

name="${name%.rs}"
tpl="${tpl%.rs}"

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

path="$(resolve "$name")"
base="${path##*/}"
file="$path.rs"
tfile="$(sidecar "$file")"
bin="$(bin_name "$path")"

tpl_file="$root/templates/$tpl.rs"
tpl_test="$root/templates/${tpl}_test.rs"
if [[ ! -f "$tpl_file" ]]; then
    echo "unknown template: $tpl" >&2
    echo "available:" >&2
    "$scripts_dir/templates.sh" >&2 || true
    exit 1
fi

"$scripts_dir/prune.sh"

cd "$root"
if [[ -e "$file" ]]; then
    die "exists: $file"
fi
if [[ -e "$tfile" ]]; then
    die "exists: $tfile"
fi
if grep -Fqx "path = \"$file\"" Cargo.toml; then
    die "already registered: $file"
fi
if grep -Fqx "name = \"$bin\"" Cargo.toml; then
    die "bin name collision: $bin"
fi

mkdir -p "$(dirname "$file")"
render "$tpl_file" "$file.new" "$path" "$base"
mv "$file.new" "$file"

if [[ -f "$tpl_test" ]]; then
    if ! grep -Fq "{{name}}_test.rs" "$tpl_file"; then
        echo "warning: $tpl_test exists but $tpl.rs never includes it; $tfile will not be compiled" >&2
    fi
    render "$tpl_test" "$tfile.new" "$path" "$base"
    mv "$tfile.new" "$tfile"
elif grep -Fq "{{name}}_test.rs" "$tpl_file"; then
    echo "warning: $file loads $tfile but $tpl_test is missing" >&2
fi

printf '\n[[bin]]\nname = "%s"\npath = "%s"\n' "$bin" "$file" >> Cargo.toml
if [[ -e "$tfile" ]]; then
    echo "created $file + $tfile from $tpl_file"
else
    echo "created $file from $tpl_file"
fi
