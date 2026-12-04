#!/bin/bash
# run.sh FILE.pl ...: each program's erasure under perl 5.42 (the roles perl
# when it declares a role), and the program under the compiler as it is, with
# CURLY_TYPE_CHECK_ALL. Writes nothing in the tree.
here=$(cd "$(dirname "$0")/../../.." && pwd)
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
for f in "$@"; do
    echo "=== $f"
    P=${CURLY_PERL:-perl}; grep -q '^\s*role ' "$f" && P=${CURLY_PERL_ROLES:?}
    b=$(basename "$f")
    if ! node "$here/bin/curlyc.ts" --erase "$f" > "$tmp/$b" 2> "$tmp/err"; then echo "erase failed: $(cat "$tmp/err")"; continue; fi
    echo "--- perl, on the erasure:"; (cd "$tmp" && "$P" "$b" 2>&1); echo "[exit $?]"
    echo "--- the compiler:"
    if (cd "$(dirname "$f")" && node "$here/bin/curlyc.ts" -o "$tmp/bin" "$b" 2>&1); then (CURLY_TYPE_CHECK_ALL=1 "$tmp/bin" 2>&1); echo "[exit $?]"; else echo "[refused, exit $?]"; fi
done
