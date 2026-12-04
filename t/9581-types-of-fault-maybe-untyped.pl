# kind: fault
# A Maybe of a typed reference asks the stamp of what is not undef (D377).
use v5.42;
my $x = [1];
say "before";
my Maybe[ArrayRef[Int]] $m = $x;
say "after";
