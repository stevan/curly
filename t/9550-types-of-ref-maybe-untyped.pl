# kind: refused
# A Maybe of a reference is no reference.
use v5.42;
my Maybe[ArrayRef[Int]] $m;
my ArrayRef[Int] $r = $m;
