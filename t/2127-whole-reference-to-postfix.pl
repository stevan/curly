# kind: refused
# perl runs it, and says nothing: the reference itself, the one it is through (T840).
use v5.42;
my $r = [1, 2];
my @refs = \$r->@*;
