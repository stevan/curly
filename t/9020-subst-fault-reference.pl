# kind: fault
# D112: a reference where a string is wanted, on the left of =~; perl matches its address.
use v5.42;
my $r = [1];
$r =~ s/x/y/;
say "after";
