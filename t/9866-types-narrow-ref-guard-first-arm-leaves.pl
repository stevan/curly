# kind: refused
# An if with more arms than one is no guard, whichever of them leaves (T974).
use v5.42;
sub go(Maybe[Int] $m, $c) {
    if ($c) { return "c"; } elsif (!defined $m) { say "x"; }
    my Int $n = $m;
    return "end";
}
