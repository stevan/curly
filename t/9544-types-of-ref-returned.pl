# kind: refused
# What a sub returns, a reference to a container of another type (D377).
use v5.42;
sub f() returns ArrayRef[Int] {
    my Str @s;
    return \@s;
}
