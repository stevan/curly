# kind: refused
# From the statement that writes it on, the variable is as declared (D394).
use v5.42;
my Maybe[Int] $m = 3;
if (defined $m) {
    $m = undef;
    my Int $n = $m;
}
