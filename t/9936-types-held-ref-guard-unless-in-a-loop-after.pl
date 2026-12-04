# kind: refused
# The guard-unless region, a write in-a-loop-after (D394). The read is not narrowed.
use v5.42;
sub take(Int $x) { say "took $x"; return 1; }
sub bump(Int $x) returns Int { return $x + 1; }
sub go(Maybe[Int] $m, $c) {
    return "left" unless defined $m;
    for my $i (1, 2) { take($m); $m = undef; }
    return "end";
}
say go(3, 0);
say go(undef, 0);
