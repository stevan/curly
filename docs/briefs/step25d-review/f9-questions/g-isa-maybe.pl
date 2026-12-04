use v5.42;
use experimental "class";
class Shape { method area() returns Int { return 1 } } class Square :isa(Shape) { method side() returns Int { return 2 } method area() returns Int { return 4 } } my Maybe[Shape] $s; say $s isa Square ? "y" : "n"; say !($s isa Square) ? "not" : "is"; my Maybe[Square] $q = Square->new; say $q isa Shape ? "up" : "no";
