# kind: fault
# T908: a limit that is not an Int; perl takes 2.5 for 2, in silence.
use v5.42;
my $l = 2.5;
my @f = split /,/, "a,b,c", $l;
say scalar(@f);
