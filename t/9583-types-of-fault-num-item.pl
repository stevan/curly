# kind: fault
# A Num among Ints is the runtime's to test, as a Num into an Int is (D368, D377).
use v5.42;
my ArrayRef[Num] $ok = [1, 2.5];
say "@$ok";
my ArrayRef[Int] $r = [1, 2.5];
say "after";
