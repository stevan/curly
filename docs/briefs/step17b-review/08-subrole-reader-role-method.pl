use v5.42; use experimental 'class';
role B { field $x :reader = "B"; }
role L :does(B) { method x { "L" } }
class C :does(L) { }
say C->new->x;
