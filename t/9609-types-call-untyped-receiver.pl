# A receiver with no type calls whatever its object has, as ever; and a file's typed variable read in a named sub is one (D384, D373).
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
my $any = $s;
say $any->side;
sub side_of_s() { return $s->side; }
say side_of_s();
sub side_of($o) { return $o->side; }
say side_of($s);
