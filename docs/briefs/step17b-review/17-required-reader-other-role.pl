use v5.42; use experimental 'class';
role A { method x; }
role B { field $x :reader = 5; }
class C :does(A, B) { }
role S :does(A) { }
class E :does(S) { method x { 7 } }
say C->new->x, E->new->x;
