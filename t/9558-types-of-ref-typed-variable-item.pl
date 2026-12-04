# kind: refused
# A typed variable's type is known as it compiles (D379).
use v5.42;
my Str $s = "x";
my ArrayRef[Int] $r = [$s];
