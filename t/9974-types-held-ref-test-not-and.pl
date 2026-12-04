# kind: refused
# The test not defined $m && $c (D393). The read is not narrowed.
use v5.42;
sub take(Int $x) { say "took $x"; return 1; }
sub bump(Int $x) returns Int { return $x + 1; }
sub go(Maybe[Int] $m, $c) {
    if (not defined $m && $c) {
    take($m);
    }
    return "end";
}
say go(3, 0);
