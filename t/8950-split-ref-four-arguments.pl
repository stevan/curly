# kind: refused
# perl does not compile it: Too many arguments for split.
use v5.42;
my $s = "a,b";
my @f = split /,/, $s, 2, 3;
