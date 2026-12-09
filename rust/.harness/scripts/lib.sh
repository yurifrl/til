# Shared helpers. Sourced by the other scripts, never executed directly.

scripts_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
harness_dir="$(dirname "$scripts_dir")"
root="$(dirname "$harness_dir")"
templates_dir="$harness_dir/templates"

# Caller's directory. `just` runs recipes in the justfile's directory, so it
# passes the invocation directory in TIL_CALLER; standalone use falls back to pwd.
caller="${TIL_CALLER:-$(pwd -P)}"

die() {
    echo "$*" >&2
    exit 1
}

# Caller's directory relative to root: "" at the root or from outside the tree,
# "algorithms" when called from rust/algorithms.
subdir() {
    local prefix="$root/"
    if [[ "$caller" == "$root" ]]; then
        return 0
    fi
    if [[ "$caller" == "$prefix"* ]]; then
        printf '%s' "${caller#"$prefix"}"
    fi
}

# Join the caller's subdir with a path argument and strip a trailing .rs.
resolve() {
    local p="$1" sub
    sub="$(subdir)"
    if [[ -n "$sub" ]]; then
        p="$sub/$p"
    fi
    printf '%s' "${p%.rs}"
}

# Cargo target name for an exercise path.
bin_name() {
    printf '%s' "${1//\//_}"
}

# Render <template> into <destination>, substituting the three placeholders:
# {{path}} (dir relative to rust/), {{name}} (its base name), {{snake}} (base
# name as a Rust identifier: "two-number-sum" -> "two_number_sum").
render() {
    local src="$1" dst="$2" path="$3" name="$4" snake="$5" line o='{' c='}'
    local p_name="${o}${o}name${c}${c}"
    local p_path="${o}${o}path${c}${c}"
    local p_snake="${o}${o}snake${c}${c}"
    while IFS= read -r line || [[ -n "$line" ]]; do
        line="${line//$p_name/$name}"
        line="${line//$p_path/$path}"
        line="${line//$p_snake/$snake}"
        printf '%s\n' "$line"
    done < "$src" > "$dst"
}
