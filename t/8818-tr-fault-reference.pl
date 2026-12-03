# kind: fault
# D112: a reference where a string is wanted; perl prints an address.
use v5.42;
my $r = [1];
my $n = ($r =~ tr/A//);
say $n;
