use v5.42; use experimental 'class';
role B { field $x = 1; method bx { $x } }
role L :does(B) { }
class C :does(L) { field $x = 2; method cx { $x } }
say C->new->bx, C->new->cx;
