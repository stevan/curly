# kind: refused
# Nor one a signature's default writes (T973).
use v5.42;
my Maybe[Int] $m = 3;
sub f($p = ($m = undef)) { return 1; }
if (defined $m) { f(); my Int $n = $m; }
