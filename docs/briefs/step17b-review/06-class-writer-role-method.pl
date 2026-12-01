use v5.42; use experimental 'class';
role R { method set_x($v) { "role" } }
class C :does(R) { field $x :writer = 1; }
say ref C->new->set_x(5);
