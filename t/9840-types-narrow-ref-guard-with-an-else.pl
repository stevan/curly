# kind: refused
# A guard has no else (T974).
use v5.42;
sub go(Maybe[Int] $m) {
    if (!defined $m) { return "left"; } else { $m = undef; }
    my Int $n = $m;
    return "end";
}
