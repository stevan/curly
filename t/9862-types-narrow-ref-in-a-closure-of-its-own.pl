# kind: refused
# A variable is narrowed in the function that declares it, and a closure is another (D391).
use v5.42;
my Maybe[Int] $m = 3;
my $f = sub { if (defined $m) { my Int $n = $m; return $n; } return 0; };
