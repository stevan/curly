# kind: refused
# the referee refuses it: a representation is the root class's.
use v5.42;
use experimental 'class';
class A :repr(ARRAY) { }
class B :isa(A) :repr(HASH) { }
