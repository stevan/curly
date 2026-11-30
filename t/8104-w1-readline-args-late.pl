# kind: refused
# A readline among the arguments makes them one list too: perl prints `5 5 a` (T782, D322, D76).
# stdin: a
use v5.42;
sub f($p, $q, @r) { return "$p $q @r" }
my $x = 1;
say f($x, ($x = 5), <STDIN>);
