# kind: refused
# What a sub returns, read from a container of another type (D376).
use v5.42;
my Str @s = ("a");
sub f() returns Int {
    return $s[0];
}
