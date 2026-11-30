# kind: fault
# perl dies: not a SCALAR reference (D330, D112).
use v5.42;
my $x = 3;
say "$$x";
