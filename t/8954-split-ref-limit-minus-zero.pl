# kind: refused
# perl folds -0 to 0 (T916).
use v5.42;
my $s = "a,b";
my ($x, $y) = split /,/, $s, -0;
