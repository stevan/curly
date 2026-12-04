# kind: refused
# An Int array is no ArrayRef[Num]: a Num could be stored through it (D377).
use v5.42;
my Int @a = (1);
my ArrayRef[Num] $r = \@a;
