use v5.42; use experimental 'class';
role R { method m { my $y = 5; $y } }
class C :does(R) { field $y = 1; }
say C->new->m;
