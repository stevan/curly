# kind: refused
# A variable is its declaration: an inner my of the name was not tested (D391).
use v5.42;
my Maybe[Int] $m = 3;
if (defined $m) {
    my Maybe[Int] $m;
    my Int $n = $m;
}
