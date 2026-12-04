# kind: fault
# A copy written at a typed place: each element is tested as it is stored (D377).
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
my @plain = (1, "two");
say "before";
say total([@plain]);
