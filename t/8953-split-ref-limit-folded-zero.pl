# kind: refused
# perl folds 1 - 1 to 0, and gives the split assigned to two scalars a limit of 3 (T916).
use v5.42;
my $s = "a,b";
my ($x, $y) = split /,/, $s, 1 - 1;
