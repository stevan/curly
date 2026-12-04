# kind: refused
# A variable a named sub writes is narrowed by no test, and the refusal says so (D391).
use v5.42;
my Maybe[Int] $m = 3;
sub clear() { $m = undef; }
if (defined $m) { clear(); my Int $n = $m; }
