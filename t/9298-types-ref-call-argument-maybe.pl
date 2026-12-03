# kind: refused
# A Maybe[Int] is no Int where a call is written either.
use v5.42;
sub f(Int $x) {
    return $x;
}
my Maybe[Int] $m = 1;
say f($m);
