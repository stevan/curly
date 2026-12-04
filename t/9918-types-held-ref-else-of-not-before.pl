# kind: refused
# The else-of-not region, a write before (D394). The read is not narrowed.
use v5.42;
sub take(Int $x) { say "took $x"; return 1; }
sub bump(Int $x) returns Int { return $x + 1; }
sub go(Maybe[Int] $m, $c) {
    if (!(defined $m)) { say "no"; } else {
    $m = undef;
    take($m);
    }
    return "end";
}
say go(3, 0);
say go(undef, 0);
