# kind: refused
# D328.
use v5.42;
my $x = "x";
my $s = \$x;
print $$s "a";
