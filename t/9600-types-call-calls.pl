# A call through a typed receiver has the type its method declares, whichever class the object is of (D383, D385).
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
my Num $area = $s->area;
my Num $w = $s->w;
my Str $name = $s->name;
my Num $twice = $s->scale(2);
say "$area $w $name $twice";
my Shape $plain = Shape->new(w => 1.5);
my Num $other = $plain->area;
my Str $both = $plain->name . "/" . $s->name;
say "$other $both";
my Shape @all = ($s, $plain);
my Num $first = $all[0]->area;
say $first + $all[1]->area;
