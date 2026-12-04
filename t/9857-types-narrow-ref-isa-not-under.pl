# kind: refused
# isa of a class that is not under the variable's type narrows nothing (D393).
use v5.42;
use experimental "class";
class Shape { }
class Square :isa(Shape) { method side() { return 1; } }
class Other { method side() { return 2; } }
my Shape $s = Square->new;
if ($s isa Other) { say $s->side; }
