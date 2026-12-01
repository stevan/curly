use v5.42;
use experimental "class";
# refuse: a representation is the root class's
class A :repr(ARRAY) { }
class B :isa(A) :repr(HASH) { }
