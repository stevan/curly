use v5.42; use experimental 'class';
role B { method x { "B" } }
role L :does(B) { field $x :reader = "L"; }
class C :does(L) { }
say C->new->x;
