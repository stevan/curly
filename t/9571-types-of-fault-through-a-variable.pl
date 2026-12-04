# kind: fault
# A [ ... ] not written at the typed place is made with no stamp (D377).
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
my $x = [1, 2];
say "before";
my ArrayRef[Int] $r = $x;
say "after";
