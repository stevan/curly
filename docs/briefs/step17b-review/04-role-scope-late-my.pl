use v5.42; use experimental 'class';
role R { method m { $late } }
my $late = 5;
class C :does(R) { }
say C->new->m;
