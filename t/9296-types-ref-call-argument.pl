# kind: refused
# A call by name is held to the sub's types where it is written, when each argument is one plain value (D373).
use v5.42;
sub f(Int $x) {
    return $x;
}
say f("three");
