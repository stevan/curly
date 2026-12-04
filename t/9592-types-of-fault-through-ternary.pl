# kind: fault
# A [ ... ] through ?: is not written at the typed place, and has no stamp (D377, D382).
use v5.42;
my $c = 1;
say "before";
my ArrayRef[Int] $r = $c ? [1] : [2];
say "after";
