# kind: fault
# D408, D112: a reference for a time; perl takes its address.
use v5.42;
my $r = [0];
my @p = localtime($r);
say scalar(@p);
