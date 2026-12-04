# kind: refused
# Nor one a closure writes (D391).
use v5.42;
my Maybe[Int] $m = 3;
my $clear = sub { $m = undef; };
if (defined $m) { $clear->(); my Int $n = $m; }
