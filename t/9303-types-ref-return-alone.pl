# kind: refused
# return; is undef to one caller and nothing to another (T951).
use v5.42;
sub f() returns Int {
    return;
}
