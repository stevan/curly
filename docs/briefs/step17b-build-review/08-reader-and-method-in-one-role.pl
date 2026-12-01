use v5.42;
use experimental 'class';
role R { field $x :reader = "reader"; method x { "method" } }
class C :does(R) { }
say C->new->x;
