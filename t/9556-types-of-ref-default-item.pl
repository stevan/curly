# kind: refused
# A plain value in a parameter's default (D379).
use v5.42;
sub f(ArrayRef[Int] $xs = ["x"]) { return 1; }
