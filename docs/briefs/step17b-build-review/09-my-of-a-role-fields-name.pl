use v5.42;
use experimental 'class';
role R { field $x = 1; method m ($y) { my $x = $y; $x } }
class C :does(R) { field $y = 2; method n { my $x = 5; $x + $y } }
say C->new->m(3), C->new->n;
