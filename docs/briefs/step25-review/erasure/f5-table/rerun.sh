#!/bin/sh
# Every row of the proposal's table "What perl does with each candidate
# syntax", rerun. PRE is what stands before the row's program: the table's
# heading says `use v5.42;` alone; rows 2, 4 and 12 need the class feature.
P=${CURLY_PERL:-perl}
d=$(mktemp -d)
row() { printf '%s\n%s\n' "$PRE" "$2" > "$d/x.pl"; echo "== row $1: $2"; (cd "$d" && "$P" x.pl 2>&1); echo "[exit $?]"; }
PRE='use v5.42; use experimental "class";'
row 1 'my Int $x = 5; say $x;'
row 2 'class Point { field $n :param :reader; } my Point $p = Point->new(n => 3); say $p->n;'
row 3 'sub f(Int $x) { $x } say f(1);'
row 4 'class C { field Int $n :param; method n { $n } }'
row 5 'my (Int $a, Str $b) = (1, "x");'
row 6 'for my Int $i (1..2) { say $i }'
row 7 'my $x : Int = 5; say $x;'
row 8 'sub f($x) : Int { $x }'
row 9 'sub f :returns(Int) ($x) { $x }'
row 10 'sub f($x --> Int) { $x } say f(1);'
row 11 'sub f($a, $b = $a --> 3) { "$a $b" } say f(5);'
row 12 'class Point { sub max { 3 } } sub f($a, $b = $a --> Point->max) { "$a [$b]" } say f(5); say f(2);'
row 13 'use B; my $x = 10 / 2; my $y = 2 ** 3; say $x; say $y; for ($x, $y) { my $f = B::svref_2object(\$_)->FLAGS; say(($f & B::SVf_IOK) ? "IOK" : "-", ($f & B::SVf_NOK) ? " NOK" : " -") }'
row 14 'my $f = (1 == 2); say "[$f]"; say $f + 0; my $n = $f + 0; say "[$n]";'
echo "---- the recommended forms the table has no row for"
row r1 'sub f($x) returns Int { $x } say f(1);'
row r2 'sub f returns Int { 3 } say f();'
row r3 'class C { method m returns Str { "a" } } say C->new->m;'
row r4 'my $f = sub ($x) returns Int { $x }; say $f->(1);'
row r5 'my $f = sub returns Int { 3 };'
row r6 'my Maybe[Int] $m = 3; say $m;'
row r7 'class Point { } my (Point $p) = (Point->new);'
row r8 'class Point { } sub f(Point $p) { 1 } say f(Point->new);'
row r9 'class Point { } class Q { field Point $p :param; }'
row r10 'class Point { field $n :param :reader; } for my Point $p (Point->new(n => 3)) { say $p->n }'
echo "---- rows 2, 4, 12 as the table heads them (use v5.42; alone)"
PRE='use v5.42;'
row 2 'class Point { field $n :param :reader; } my Point $p = Point->new(n => 3); say $p->n;'
row 4 'class C { field Int $n :param; method n { $n } }'
row 12 'class Point { sub max { 3 } } sub f($a, $b = $a --> Point->max) { "$a [$b]" } say f(5); say f(2);'
