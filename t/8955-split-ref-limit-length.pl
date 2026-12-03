# kind: refused
# perl folds length("") to 0 (T916).
use v5.42;
my $s = "a,b";
my @f = split /,/, $s, length("");
