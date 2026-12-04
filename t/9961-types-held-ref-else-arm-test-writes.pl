# kind: refused
# The else-arm region, a write in its test (T970). The read is not narrowed.
use v5.42;
sub take(Int $x) { say "took $x"; return 1; }
sub bump(Int $x) returns Int { return $x + 1; }
sub go(Maybe[Int] $m, $c) {
    my $r = !(defined($m) && !defined($m = undef)) ? 0 : take($m);
    return "end";
}
say go(3, 0);
