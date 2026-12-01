use v5.42; use experimental 'class';
role B { field $b = 1; }
role L :does(B) { method m { $b } }
class C :does(L) { }
say C->new->m;
