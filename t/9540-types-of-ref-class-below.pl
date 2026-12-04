# kind: refused
# A Square array is no ArrayRef[Shape]: a Shape could be stored through it (D377).
use v5.42;
use experimental "class";
class Shape { }
class Square :isa(Shape) { }
my Square @sq;
my ArrayRef[Shape] $r = \@sq;
