# lib/open.pm stands for a program's own lib/Open.pm on a case-insensitive file system (macOS), where perl's `require open` finds it first under -I
cd "$(dirname "$0")"; $CURLY_PERL -I lib main.pl | od -c; echo "exit $?"
for p in strict warnings feature utf8 experimental builtin version; do mkdir -p alt/$p; printf 'use v5.42;\nsay "own %s";\n' $p > alt/$p/$p.pm; echo "== own $p.pm:"; $CURLY_PERL -I alt/$p -I lib main.pl 2>&1 | head -3; done
