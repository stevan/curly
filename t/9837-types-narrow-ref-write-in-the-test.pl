# kind: refused
# A test with a write of the variable narrows nothing (T970).
use v5.42;
my Maybe[Int] $m = 3;
if (defined $m && !defined($m = undef)) { my Int $n = $m; }
