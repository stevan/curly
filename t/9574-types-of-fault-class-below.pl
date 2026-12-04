# kind: fault
# A Square array is no ArrayRef[Shape] (D377).
use v5.42;
use experimental "class";
class Shape { }
class Square :isa(Shape) { }
sub pass($x) { return $x; }
my Square @sq = (Square->new);
my Shape @sh = (Square->new);
my ArrayRef[Shape] $ok = pass(\@sh);
say scalar(@$ok);
my ArrayRef[Shape] $r = pass(\@sq);
say "after";
