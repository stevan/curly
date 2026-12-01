# kind: refused
# the referee refuses it: a class with a representation is no subclass of perl's class.
use v5.42;
use experimental 'class';
class P { }
class B :repr(ARRAY) :isa(P) { }
