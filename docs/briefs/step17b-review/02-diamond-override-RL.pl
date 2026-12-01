use v5.42; use experimental 'class';
role B { method m { "B" } }
role L :does(B) { method m { "L" } }
role R :does(B) { }
class C :does(R, L) { }
say C->new->m;
