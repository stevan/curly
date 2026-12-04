# kind: refused
# A guard is the one arm of its if (T974).
use v5.42;
sub go(Maybe[Int] $m, $c) {
    if ($c) { say "c"; } elsif (!defined $m) { return "left"; }
    my Int $n = $m;
    return "end";
}
