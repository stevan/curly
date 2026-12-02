use v5.42;
use experimental 'class';
use Test qw(Point Shape);
use Shape;
class Point { method hi { "Point hi" } }
class Other { method hi { "Other hi" } }
say Point->new->hi;
say Shape->new->hi;
class Kid :isa(Point) { }
say Kid->new->hi;
