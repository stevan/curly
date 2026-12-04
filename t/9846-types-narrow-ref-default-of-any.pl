# kind: refused
# $v //= E narrows only when E is of the type: an Any may be undef (T975).
use v5.42;
sub f() { return undef; }
my Maybe[Int] $m;
$m //= f();
my Int $n = $m;
