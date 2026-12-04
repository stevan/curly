# kind: fault
# Undef is no reference, but in a Maybe of one (D366).
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
my $u;
my Maybe[ArrayRef[Int]] $m = $u;
say defined($m) ? "set" : "undef";
say total($u);
