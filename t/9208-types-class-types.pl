# A class's name is a type: an object of it, or of a subclass (D366).
use v5.42;
use experimental "class";
class Shape {
    field Str $name :param :reader;
    method area returns Num { return 0; }
}
class Square :isa(Shape) {
    field Num $side :param;
    method area returns Num { return $side * $side; }
}
sub describe(Shape $s) returns Str {
    return $s->name . " " . $s->area;
}
my Shape $aa = Shape->new(name => "blob");
my Square $bb = Square->new(name => "square", side => 3);
my Shape $c = $bb;
my Maybe[Shape] $none;
my Maybe[Shape] $some = $bb;
say describe($aa);
say describe($bb);
say describe($c);
say defined($none) ? "some" : "none";
say describe($some // $aa);
