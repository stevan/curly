#!/bin/sh
# cmp.sh DIR: perl with the referee against the compiler, for DIR/main.pl
# and DIR/lib; run from the repository's root.
d=docs/briefs/step18d-review/$1
echo "--- perl"; ${CURLY_PERL:-perl} -It/oracle -Mimporter -I$d/lib $d/main.pl; echo "[exit $?]"
echo "--- curlyc"; node bin/curlyc.ts -I $d/lib -o build/review-$1 $d/main.pl && build/review-$1; echo "[exit $?]"
