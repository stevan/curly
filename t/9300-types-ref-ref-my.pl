# kind: refused
# A reference would let untyped code write the variable.
use v5.42;
my Int $n = 5;
my $r = \$n;
