# kind: refused
# A guard whose own test writes the variable (T970).
use v5.42;
sub go(Maybe[Int] $m) {
    return "left" unless defined($m) && !defined($m = undef);
    my Int $n = $m;
    return "end";
}
