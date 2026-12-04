# kind: fault
# A container with no stamp does not go in; a copy written there does (D377).
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
my @plain = (1, 2);
say total([@plain]);
say total(\@plain);
