# $self is of the class its method is written in: a method it has is typed, and one its subclasses supply is called as ever (D383, D384).
use v5.42;
use experimental "class";
class Shape {
    method name() returns Str { return "shape"; }
    method describe() returns Str {
        my Str $n = $self->name;
        return $n . " of area " . $self->area;
    }
}
class Square :isa(Shape) {
    field Num $side :param;
    method area() returns Num { return $side * $side; }
    method name() returns Str { return "square"; }
}
say Square->new(side => 3)->describe;
