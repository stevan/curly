# kind: refused
# Nothing uses the main file; under the referee the attribute is taken and does nothing.
use v5.42;
sub f :export ($x) {
    return $x;
}
