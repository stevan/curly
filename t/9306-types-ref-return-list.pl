# kind: refused
# A sub with returns gives one value (T951).
use v5.42;
sub f() returns Int {
    return (1, 2);
}
