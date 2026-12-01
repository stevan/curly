#!/bin/sh
# The referee of representations (D338): FILE.pl translated, then run by
# perl 5.42, or by the roles perl when the program declares a role (D334).
# Arguments after the file go to the program.
set -e
here=$(dirname "$0")
src=$1; shift
perl=${CURLY_PERL:-perl}
if grep -q '^role[[:space:]][[:space:]]*[A-Z]' "$src"; then perl=${CURLY_PERL_ROLES:-/opt/perl-5.42-roles/bin/perl}; fi
tmp=$(mktemp "${TMPDIR:-/tmp}/repr.XXXXXX")
trap 'rm -f "$tmp"' EXIT
"$perl" "$here/translate.pl" "$src" > "$tmp"
set +e
"$perl" "$tmp" "$@"
