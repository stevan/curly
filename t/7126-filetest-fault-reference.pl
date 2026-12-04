# kind: fault
# D401, D112: a reference for a name; perl asks of a file named for its address.
use v5.42;
my $r = [1];
say -d $r ? "y" : "n";
