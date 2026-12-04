# kind: refused
# The while region, a write in-a-branch-before (D394). The read is not narrowed.
use v5.42;
sub take(Int $x) { say "took $x"; return 1; }
sub bump(Int $x) returns Int { return $x + 1; }
sub go(Maybe[Int] $m, $c) {
    while (defined $m) {
    if ($c) { $m = undef; }
    take($m);
    last;
    }
    return "end";
}
say go(3, 0);
say go(undef, 0);
