# kind: refused
# perl folds 1 + 1 to 2.
use v5.42;
my $s = "a,b";
my @f = split /,/, $s, 1 + 1;
