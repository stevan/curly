# kind: refused
# The right side of $v = E is read narrowed, and nothing after it (T972).
use v5.42;
sub next_of(Int $x) returns Maybe[Int] { return $x < 3 ? $x + 1 : undef; }
my Maybe[Int] $m = 1;
if (defined $m) {
    $m = next_of($m);
    my Int $n = $m;
}
