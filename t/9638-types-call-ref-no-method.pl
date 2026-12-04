# kind: refused
# A method the receiver's type does not have, the type written (D384).
use v5.42;
use experimental "class";
class Shape {
    field Num $w :param :reader;
    method area() returns Num { return $w * $w; }
    method scale(Num $by) returns Num { return $w * $by; }
    method name() returns Str { return "shape"; }
}
class Square :isa(Shape) {
    method area() returns Int { return 4; }
    method name() returns Str { return "square"; }
    method side() returns Num { return 2; }
}
my Shape $s = Square->new(w => 3);
say $s->side;
