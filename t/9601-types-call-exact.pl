# SUPER::, a my method and a class method called on a class's name name one sub exactly, and have its type (D383).
use v5.42;
use experimental "class";
class Shape {
    field Num $w :param;
    sub unit($class) returns Shape { return $class->new(w => 1); }
    sub sized($class, Num $w) returns Shape { return $class->new(w => $w); }
    my method half() returns Num { return $w / 2; }
    method area() returns Num { return $w * $w; }
    method quarter() returns Num { my Num $h = $self->&half; return $h / 2; }
}
class Square :isa(Shape) {
    method area() returns Num { my Num $base = $self->SUPER::area; return $base + 1; }
}
my Shape $u = Shape->unit;
my Shape $big = Square->sized(4);
my Num $a1 = $u->area;
my Num $a2 = $big->area;
my Num $q = $big->quarter;
say "$a1 $a2 $q ", Shape->sized(3)->area;
