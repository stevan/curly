# kind: refused
# the roles perl dies (T808-conflict): an inherited method resolves no conflict.
use v5.42;
use experimental 'class';
role A { method s { "A" } }
role B { method s { "B" } }
class P { method s { "base" } }
class C :isa(P) :does(A, B) { }
