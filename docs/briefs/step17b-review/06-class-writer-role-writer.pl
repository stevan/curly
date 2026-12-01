use v5.42; use experimental 'class';
role R { field $x :writer = 1; method x { $x } }
class C :does(R) { field $y :writer(set_x) = 2; method y { $y } }
my $c = C->new; $c->set_x(5); say $c->x, $c->y;
