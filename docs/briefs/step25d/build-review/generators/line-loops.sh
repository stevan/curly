#!/bin/bash
# line-loops.sh: D396. A typed `my` given a line in the test of a loop, in
# each shape found, on an input whose last line is "0" with no newline (perl
# goes on only where it tests the line with defined). One line each: the
# loop, perl's output on the erasure, the build's.
here=$(cd "$(dirname "$0")/.." && pwd); tmp=$(mktemp -d); printf 'a\n0' > $tmp/in
while IFS= read -r W; do cat > $tmp/l.pl <<EOF
use v5.42;
my \$c = 0;
$W
say "end \$c";
EOF
echo "$W => $(STDIN_FILE=$tmp/in "$here/run.sh" $tmp/l.pl 2>&1 | grep -v '^---\|^===' | tr '\n' '|')"; done <<'EOF'
while (my Str $l = <STDIN>) { $c++; }
while (defined(my Str $l = <STDIN>)) { $c++; }
while (my (Str $l) = <STDIN>) { $c++; last; }
while (my Str $l = readline(STDIN)) { $c++; }
while (my Str $l = <<>>) { $c++; }
while (my Str $l = <STDIN> // "") { $c++; last; }
while (my Str $l = scalar(<STDIN>)) { $c++; }
while ((my Str $l = <STDIN>)) { $c++; }
while (defined((my Str $l = <STDIN>))) { $c++; }
while (+(my Str $l = <STDIN>)) { $c++; }
while (my Str $l = +<STDIN>) { $c++; }
while (not not defined(my Str $l = <STDIN>)) { $c++; }
while (!defined(my Str $l = <STDIN>)) { $c++; last; }
while ((my Str $l = <STDIN>) && $c < 9) { $c++; }
until (!defined(my Str $l = <STDIN>)) { $c++; }
until (my Str $l = <STDIN>) { $c++; last; }
$c++ while (my Str $l = <STDIN>);
while (my Any $l = <STDIN>) { $c++; }
while (my Maybe[Str] $l = <STDIN>) { $c++; }
while (my Bool $l = <STDIN>) { $c++; }
while (my Num $l = <STDIN>) { $c++; }
while (my Int $l = <STDIN>) { $c++; }
LINE: while (my Str $l = <STDIN>) { $c++; next LINE; }
if (my Str $l = <STDIN>) { $c++; }
if (defined(my Str $l = <STDIN>)) { $c++; }
for (my Str $l = <STDIN>; defined $l; $l = <STDIN>) { $c++; }
chomp(my Str $l = <STDIN>); $c++;
my Str $l = <STDIN>; $c++;
while (my Str $l = <STDIN>) { $c++; while (my Str $l = <STDIN>) { $c += 10; } }
while (my Str $l = <STDIN>) { $c++ } while (my Str $l = <STDIN>) { $c++ }
while (my Str $l = <STDIN>) { $c++; $l = undef; }
my @f; while (my Str $l = <STDIN>) { push @f, sub returns Str { return $l; }; } $c = join "", map { $_->() } @f;
EOF
rm -rf $tmp
