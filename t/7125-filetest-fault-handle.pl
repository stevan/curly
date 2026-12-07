# kind: fault
# D401, D112: a handle for a name; perl asks of the handle's file, and says 1.
use v5.42;
open(my $f, ">", "a") or die "no\n";
say -e $f ? "y" : "n";
