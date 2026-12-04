# kind: fault
# A [ ... ] in a list assigned is not written at a typed place (D377, D382).
use v5.42;
say "before";
my (ArrayRef[Int] $a1, Int $n) = ([1], 2);
say "after";
