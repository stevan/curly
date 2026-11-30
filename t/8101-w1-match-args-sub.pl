# kind: refused
# The same through a sub that assigns $x: perl prints `7 0 a b` (T782, D322, D76).
use v5.42;
my $x = 1;
sub g() { $x = 7; 0 }
sub f($p, $q, @r) { return "$p $q @r" }
say f($x, g(), "ab" =~ /(a)(b)/);
