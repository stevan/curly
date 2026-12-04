# kind: refused
# A last statement that is an expression is a return of it (T951).
use v5.42;
sub f() returns Int {
    my $s = 1;
    "str";
}
