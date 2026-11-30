# kind: fault
# perl dies: not an ARRAY reference (D328, D112).
use v5.42;
my $x = 3;
say "@$x";
