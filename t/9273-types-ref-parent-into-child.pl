# kind: refused
# A class is under its parents, and not they under it.
use v5.42;
use experimental "class";
class A { }
class B :isa(A) { }
my B $b1 = A->new;
