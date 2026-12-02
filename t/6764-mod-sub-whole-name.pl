# kind: refused
# perl takes it (T734).
use v5.42;
sub A::f() {
    return 1;
}
