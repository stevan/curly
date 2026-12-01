use v5.42; use experimental 'class';
role B { method m { "B" } }
role L :does(B) { method m { "L" } }
role R :does(B) { method m { "R" } }
class C :does(L, R) { }
say C->new->m;
