# kind: fault
# What a sub gives back is tested at its way out (T951).
use v5.42;
sub f($x) returns Int {
    return $x;
}
say f(1);
say f("s");
