# kind: refused
# A typed reference passed where another type is wanted (D373, D377).
use v5.42;
sub total(ArrayRef[Int] $xs) { return 1; }
my ArrayRef[Str] $s = ["a"];
say total($s);
