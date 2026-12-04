#!/bin/bash
# run.sh FILE.pl ...: each program's erasure under perl 5.42 (the roles perl
# when it declares a role), then the program under the build with
# CURLY_TYPE_CHECK_ALL, CURLY_GC_STRESS and CURLY_GC_POISON. Writes nothing
# in the tree. CURLY_I="-I lib" for a program with modules.
here=$(cd "$(dirname "$0")/../../../.." && pwd)
for f in "$@"; do
    tmp=$(mktemp -d)
    echo "=== $(basename "$f")"
    P=${CURLY_PERL:-perl}; grep -q '^\s*role ' "$f" && P=${CURLY_PERL_ROLES:?}
    b=$(basename "$f")
    if ! node "$here/bin/curlyc.ts" --erase "$f" > "$tmp/$b" 2> "$tmp/err"; then echo "erase failed: $(cat "$tmp/err")"; else
    echo "--- perl, on the erasure:"; (cd "$tmp" && "$P" "$b" 2>&1); echo "[exit $?]"; fi
    echo "--- the compiler:"
    if (cd "$(dirname "$f")" && node "$here/bin/curlyc.ts" $CURLY_I -o "$tmp/bin" "$b" 2>&1); then (CURLY_TYPE_CHECK_ALL=1 CURLY_GC_STRESS=1 CURLY_GC_POISON=1 "$tmp/bin" 2>&1); echo "[exit $?]"; else echo "[refused, exit $?]"; fi
    rm -rf "$tmp"
done
