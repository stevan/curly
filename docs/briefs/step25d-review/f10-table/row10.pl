use v5.42;
use experimental "class"; class Shape { method area() { return 1 } } class Square :isa(Shape) { method side() { return 2 } } my Shape $s = Square->new; if ($s isa Square) { say $s->side; }
