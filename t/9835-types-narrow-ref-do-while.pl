# kind: refused
# The block of do { } while runs before its test (D394, T975).
use v5.42;
my Maybe[Int] $m;
do { my Int $n = $m; } while (defined $m);
