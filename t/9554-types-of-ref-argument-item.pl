# kind: refused
# A plain value in an argument written at a typed parameter (D379).
use v5.42;
sub total(ArrayRef[Int] $xs) { return 1; }
say total([1, true]);
