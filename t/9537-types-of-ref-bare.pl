# kind: refused
# A typed reference with nothing assigned would be undef (D369).
use v5.42;
my ArrayRef[Int] $r;
