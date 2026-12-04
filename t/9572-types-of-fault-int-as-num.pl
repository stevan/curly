# kind: fault
# An Int array is no ArrayRef[Num], as the program runs too (D377).
use v5.42;
sub pass($x) { return $x; }
my Int @a = (1);
my ArrayRef[Int] $ok = pass(\@a);
say scalar(@$ok);
my ArrayRef[Num] $r = pass(\@a);
say "after";
