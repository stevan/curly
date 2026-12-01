use v5.42; use experimental 'class';
role R { method m { $x } field $x = 1; }
class C :does(R) { }
say C->new->m;
