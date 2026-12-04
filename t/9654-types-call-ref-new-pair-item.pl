# kind: refused
# A [ ... ] among the pairs of new is at a typed place (D386, D379).
use v5.42;
use experimental "class";
class P { field ArrayRef[Int] $xs :param; }
my $p = P->new(xs => [1, "two"]);
