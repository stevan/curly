# kind: refused
# An assignment narrows nothing (D395).
use v5.42;
my Maybe[Int] $m;
$m = 5;
my Int $n = $m;
