use v5.42; use experimental 'class';
role R { method m; method m { "def" } }
class C :does(R) { }
say C->new->m;
