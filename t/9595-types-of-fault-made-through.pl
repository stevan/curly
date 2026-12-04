# kind: fault
# A store through an undef Maybe of a typed reference makes a container with no stamp (T956, D377).
use v5.42;
my Maybe[ArrayRef[Int]] $m;
say "before";
$m->[0] = 1;
say "after";
