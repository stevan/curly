# kind: fault
# What is no reference.
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
my $s = "x";
say "before";
say total($s);
