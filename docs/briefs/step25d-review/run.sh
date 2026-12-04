#!/bin/bash
# run.sh FILE.pl ...: each program's erasure under perl 5.42 (the roles perl
# when it declares a role), and the program under the compiler as it is, with
# CURLY_TYPE_CHECK_ALL. A FILE.in beside a program is its stdin; a
# FILE.pl.txt is a program the parser does not take, which the run says.
# Writes nothing in the tree.
# `./run.sh $(find . -name '*.pl' -o -name '*.pl.txt' | sort) > OUTPUT.txt`
# is how OUTPUT.txt was made.
here=$(cd "$(dirname "$0")/../../.." && pwd)
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
for f in "$@"; do
    echo "=== $f"
    f=$(realpath "$f")
    P=${CURLY_PERL:-perl}; grep -q 'role ' "$f" && P=${CURLY_PERL_ROLES:?}
    b=$(basename "$f" .txt); in=/dev/null; [ -f "${f%.pl*}.in" ] && in="${f%.pl*}.in"
    mkdir -p "$tmp/src"; cp "$f" "$tmp/src/$b"
    if ! (cd "$tmp/src" && node "$here/bin/curlyc.ts" --erase "$b" > "$tmp/$b" 2> "$tmp/err"); then echo "not in the language: $(cat "$tmp/err")"; continue; fi
    echo "--- perl, on the erasure:"; (cd "$tmp" && "$P" "$b" < "$in" 2>&1); echo "[exit $?]"
    echo "--- the compiler:"
    if (cd "$tmp/src" && node "$here/bin/curlyc.ts" -o "$tmp/bin" "$b" 2>&1); then (CURLY_TYPE_CHECK_ALL=1 "$tmp/bin" < "$in" 2>&1); echo "[exit $?]"; else echo "[refused, exit $?]"; fi
done
