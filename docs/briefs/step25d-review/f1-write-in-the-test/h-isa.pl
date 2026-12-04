use v5.42;
use experimental "class";
class Shape { method area() returns Int { return 1 } } class Square :isa(Shape) { method side() returns Int { return 2 } method area() returns Int { return 4 } } my Shape $s = Square->new; if ($s isa Square && !(($s = Shape->new) isa Square)) { say $s isa Square ? "still" : "gone"; }
