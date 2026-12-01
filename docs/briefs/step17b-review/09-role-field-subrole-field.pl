use v5.42; use experimental 'class';
role B { field $x = 1; method bx { $x } }
role L :does(B) { field $x = 2; method lx { $x } }
class C :does(L) { }
say C->new->bx, C->new->lx;
