# kind: refused
# The write $m //= 5 if $c; before the read (D368, D394). The read is not narrowed.
use v5.42;
sub take(Int $x) { say "took $x"; return 1; }
sub bump(Int $x) returns Int { return $x + 1; }
sub go(Maybe[Int] $m, $c) {
    if (defined $m) {
    $m //= 5 if $c;
    take($m);
    }
    return "end";
}
say go(3, 0);
