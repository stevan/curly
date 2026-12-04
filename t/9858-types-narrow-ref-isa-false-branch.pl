# kind: refused
# isa false says nothing (D393).
use v5.42;
use experimental "class";
class Shape { }
class Square :isa(Shape) { method side() { return 1; } }
my Shape $s = Square->new;
if (!($s isa Square)) { say "no"; } else { say $s->side; }
unless ($s isa Square) { say $s->side; }
