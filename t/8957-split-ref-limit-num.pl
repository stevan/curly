# kind: refused
# perl takes 2.5 for 2, in silence (T908).
use v5.42;
my $s = "a,b";
my @f = split /,/, $s, 2.5;
