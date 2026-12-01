use v5.42; use experimental 'class';
my $n = 0;
role B { field $b = ++$n; method bb { $b } method inc { $b += 10 } }
role L :does(B) { }
role R :does(B) { }
class C :does(L, R) { }
my $c = C->new; say $c->bb, " ", $n; $c->inc; say $c->bb;
