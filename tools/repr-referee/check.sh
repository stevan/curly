#!/bin/sh
# The referee's own tests: each t/NAME.pl beside a t/NAME.plain.pl, written
# by hand as the blessed packages it means, must print what that prints
# (stdout, stderr, exit); each t/refuse-*.pl must be refused by translate.pl
# with the words of its `# refuse:` line; each t/dies-*.pl must die (255)
# with its `# dies:` line's words. Run from anywhere.
here=$(cd "$(dirname "$0")" && pwd)
perl=${CURLY_PERL:-perl}
tmp=$(mktemp -d "${TMPDIR:-/tmp}/reprt.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
n=0; bad=0
cd "$here/t"
for p in *.plain.pl; do
    f=${p%.plain.pl}.pl; n=$((n+1))
    "$here/run.sh" "$f" > "$tmp/a" 2>&1; echo "exit $?" >> "$tmp/a"
    "$perl" "$p" > "$tmp/b" 2>&1; echo "exit $?" >> "$tmp/b"
    sed "s/$p/$f/g" "$tmp/b" > "$tmp/b2"
    if ! cmp -s "$tmp/a" "$tmp/b2"; then echo "FAIL $f"; diff "$tmp/a" "$tmp/b2"; bad=$((bad+1)); fi
done
for f in refuse-*.pl; do
    n=$((n+1)); want=$(sed -n 's/^# refuse: //p' "$f")
    if [ -z "$want" ]; then echo "FAIL $f: no words on a # refuse: line"; bad=$((bad+1)); continue; fi
    "$perl" "$here/translate.pl" "$f" > /dev/null 2> "$tmp/e"; st=$?
    if [ $st -ne 2 ] || ! grep -qF -- "$want" "$tmp/e"; then echo "FAIL $f (exit $st): $(cat "$tmp/e")"; bad=$((bad+1)); fi
done
for f in dies-*.pl; do
    n=$((n+1)); want=$(sed -n 's/^# dies: //p' "$f")
    if [ -z "$want" ]; then echo "FAIL $f: no words on a # dies: line"; bad=$((bad+1)); continue; fi
    "$here/run.sh" "$f" > /dev/null 2> "$tmp/e"; st=$?
    if [ $st -ne 255 ] || ! grep -qF -- "$want" "$tmp/e"; then echo "FAIL $f (exit $st): $(cat "$tmp/e")"; bad=$((bad+1)); fi
done
echo "$n tests, $bad failed"
[ $bad -eq 0 ]
