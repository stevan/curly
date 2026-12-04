#!/bin/bash
# run.sh FILE.pl ...: each program's erasure under perl 5.42 (the roles perl
# when it declares a role), then the program under the build with
# CURLY_TYPE_CHECK_ALL, CURLY_GC_STRESS and CURLY_GC_POISON. Writes nothing
# in the tree. STDIN_FILE=path gives both the same input (default none);
# CURLY_ROOT=dir runs another copy of the compiler (generators/broken.py).
here=${CURLY_ROOT:-$(cd "$(dirname "$0")/../../../.." && pwd)}
in=$(realpath "${STDIN_FILE:-/dev/null}")
for f in "$@"; do
    tmp=$(mktemp -d)
    echo "=== $(basename "$f")"
    P=${CURLY_PERL:-perl}; grep -q '^\s*role ' "$f" && P=${CURLY_PERL_ROLES:?}
    b=$(basename "$f"); b=${b%.txt}
    cp "$f" "$tmp/src-$b"
    if ! (cd "$tmp" && mv "src-$b" "$b" && node "$here/bin/curlyc.ts" --erase "$b" > "erased-$b" 2> err); then echo "erase failed: $(cat "$tmp/err")"; else
    echo "--- perl, on the erasure:"; (cd "$tmp" && mv "$b" "annotated-$b" && mv "erased-$b" "$b" && "$P" "$b" 2>&1 < "$in"; echo "[exit $?]"; mv "$b" "erased-$b"; mv "annotated-$b" "$b"); fi
    echo "--- the compiler:"
    if (cd "$tmp" && node "$here/bin/curlyc.ts" -o "$tmp/bin" "$b" 2>&1); then (CURLY_TYPE_CHECK_ALL=1 CURLY_GC_STRESS=1 CURLY_GC_POISON=1 "$tmp/bin" 2>&1 < "$in"); echo "[exit $?]"; else echo "[refused, exit $?]"; fi
    rm -rf "$tmp"
done
