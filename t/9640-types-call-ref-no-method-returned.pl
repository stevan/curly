# kind: refused
# A call's returns is a written type (D384).
use v5.42;
use experimental "class";
class Shape { sub unit($class) returns Shape { return $class->new; } }
class Square :isa(Shape) { method side() { return 1; } }
say Square->unit->side;
