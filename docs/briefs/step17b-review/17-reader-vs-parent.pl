use v5.42; use experimental 'class';
role R { field $x :reader = "role"; } class P { method x { "parent" } method y { "py" } }
role S { method y { "role" } } class Q { field $y :reader = "q"; }
class C :isa(P) :does(R) { } class D :isa(Q) :does(S) { }
say C->new->x, " ", D->new->y;
