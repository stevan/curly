use v5.42; use experimental 'class';
role A { method m { "A" } }
role B { method m { "B" } }
role L :does(A, B) { method m { "L" } }
class C :does(L) { }
say C->new->m;
