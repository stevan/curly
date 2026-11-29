# kind: refused
# Through a method call: perl prints `5 5 a b` (T782, D322, D76).
use v5.42;
use experimental 'class';
class C { method m($p, $q, @r) { return "$p $q @r" } }
my $o = C->new;
my $x = 1;
say $o->m($x, ($x = 5), "ab" =~ /(a)(b)/);
