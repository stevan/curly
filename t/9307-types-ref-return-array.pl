# kind: refused
# A sub with returns gives one value (T943).
use v5.42;
sub f() returns Int {
    my @l = (1, 2);
    return @l;
}
