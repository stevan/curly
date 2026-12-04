# kind: refused
# An object with no representation is no ArrayRef.
use v5.42;
use experimental "class";
class A { }
my ArrayRef $r = A->new;
