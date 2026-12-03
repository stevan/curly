# kind: refused
# perl takes "2" for the number 2.
use v5.42;
my $s = "a,b";
my @f = split /,/, $s, "2";
