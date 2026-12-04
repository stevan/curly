# kind: refused
# A plain value in a [ ... ] written at a typed place (D379).
use v5.42;
my ArrayRef[Int] $r = [1, "two"];
