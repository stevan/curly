use v5.42; use experimental 'class';
role R { field $x :writer = 1; method x { $x } }
class C :does(R) { method set_x($v) { "class" } }
say C->new->set_x(5);
