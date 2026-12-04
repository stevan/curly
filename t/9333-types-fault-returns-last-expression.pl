# kind: fault
# A last expression is a return (T951).
use v5.42;
sub f($x) returns Int {
    $x;
}
say f(1);
say f(1.5);
