use v5.42; use experimental 'class';
class C { method m { $late } }
my $late = 5;
say C->new->m;
