# kind: fault
# Nor a Num array an ArrayRef[Int] (D377).
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
sub pass($x) { return $x; }
my Num @n = (1, 2);
say "before";
say total(pass(\@n));
