# kind: refused
# the referee refuses it: a subclass has its parent's representation.
use v5.42;
use experimental 'class';
class A :repr(ARRAY) { }
class B :isa(A) { field $x = 1; }
