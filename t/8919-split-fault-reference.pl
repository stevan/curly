# kind: fault
# D112: a reference where a string is wanted; perl splits its address.
use v5.42;
my $r = [1];
my @f = split /x/, $r;
say scalar(@f);
