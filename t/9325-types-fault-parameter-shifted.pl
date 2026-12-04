# kind: fault
# An empty array among the arguments moves the rest along (T952).
use v5.42;
sub three(Int $n, Num $x, Num $z = 0) returns Str {
    return "n=$n x=$x z=$z";
}
my @e = ();
say three(1, 2.5);
say three(@e, 2.5, 1.5);
