use v5.42; use experimental 'class';
role R { field $x :reader = "role"; }
class C :does(R) { field $y :reader(x) = "class"; }
say C->new->x;
