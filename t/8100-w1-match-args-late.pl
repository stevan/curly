# kind: refused
# perl prints `5 5 a b`: a match among the arguments makes them one list, and
# perl reads $x late, after ($x = 5) (T782, D322, D76).
use v5.42;
sub f($p, $q, @r) { return "$p $q @r" }
my $x = 1;
say f($x, ($x = 5), "ab" =~ /(a)(b)/);
