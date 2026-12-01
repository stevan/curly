# kind: refused
# the roles perl composes it again through the sub-role (T825): B.f B.f B.a B.a.
use v5.42;
use experimental 'class';
role B { field $n = 0; }
role L :does(B) { }
class P :does(B) { }
class C :isa(P) :does(L) { }
