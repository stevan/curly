# The modifier-unless region, no write (D394). The read is narrowed.
use v5.42;
sub take(Int $x) { say "took $x"; return 1; }
sub bump(Int $x) returns Int { return $x + 1; }
sub go(Maybe[Int] $m, $c) {
    take($m) unless !(defined $m);
    return "end";
}
say go(3, 0);
say go(undef, 0);
