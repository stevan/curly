use v5.42;
use experimental "class";
class Shape { method area() returns Int { return 1 } } class Square :isa(Shape) { method side() returns Int { return 2 } method area() returns Int { return 4 } } my Maybe[Square] $q; say defined($q) ? $q->side : "undef"; say $q ? $q->side : "undef";
