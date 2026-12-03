# kind: refused
# The second argument, the first being one value.
use v5.42;
sub f(Int $x, Bool $loud) {
    return $x;
}
my Int $n = 1;
say f($n + 1, 0);
