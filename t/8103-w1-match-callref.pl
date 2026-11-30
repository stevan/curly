# kind: refused
# Through a reference to a sub: perl prints `5 5 a b` (T782, D322, D76).
use v5.42;
my $f = sub ($p, $q, @r) { return "$p $q @r" };
my $x = 1;
say $f->($x, ($x = 5), "ab" =~ /(a)(b)/);
