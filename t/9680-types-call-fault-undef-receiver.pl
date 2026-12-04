# kind: fault
# A Maybe[C] receiver that is undef is the fault it was (D387).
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
my Maybe[Shape] $m = Shape->new(w => 2);
say $m->area;
$m = undef;
say $m->area;
