# kind: refused
# A requirement met by a parent's method with no annotation, in a class with an empty block (T966).
use v5.42;
use experimental "class";
role Named { method name returns Str; }
class P { method name() { return [1]; } }
class C :isa(P) :does(Named) { }
