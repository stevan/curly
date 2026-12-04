# kind: refused
# What new gives is of its class, and its methods have their types (D383).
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
my Str $n = "x";
my Bool $ok = Shape->new(w => 1)->name;
