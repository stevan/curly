# kind: fault
# Through a receiver with no type nothing is held where the call is written, and the method tests its own (D383, T952).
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
my $any = Square->new(w => 3);
my $x = "x";
say $any->scale(2);
say $any->scale($x);
