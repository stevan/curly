# kind: refused
# An element passed to a parameter of another type (D373, D376).
use v5.42;
my Str @s = ("a");
sub f(Int $n) {
    return $n;
}
say f($s[0]);
