# kind: refused
# A guard's last statement leaves, with no modifier of its own (T974).
use v5.42;
sub go(Maybe[Int] $m, $quiet) {
    if (!defined $m) { say "undef"; return "left" if $quiet; }
    my Int $n = $m;
    return "end";
}
