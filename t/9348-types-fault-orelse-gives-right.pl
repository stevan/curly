# kind: fault
# // gives its right side when the left is undef (T953).
use v5.42;
my Maybe[Int] $m;
my Maybe[Int] $four = 4;
my Maybe[Int] $r = $four // 2.5;
say $r;
my Maybe[Int] $q = $m // 2.5;
say "after";
