use v5.42; use experimental 'class';
role B { method m { "B" } }
role L :does(B) { method m { "L" } }
class C :does(L) { }
say C->new->m;
