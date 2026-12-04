# kind: refused
# A reference whose own type cannot fit (D379).
use v5.42;
my Str @strs = ("a");
my ArrayRef[Int] $r = \@strs;
