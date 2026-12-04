# kind: refused
# A plain value in what a sub returns (D379).
use v5.42;
sub f() returns ArrayRef[Bool] {
    return [true, 1];
}
