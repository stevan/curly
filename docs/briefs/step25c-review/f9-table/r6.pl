use v5.42;
use experimental "class";
class Shape { method scale(Num $by) { return $by } }
class Square :isa(Shape) { field $side :param; }
my Shape $s = Square->new(side => 3);
say $s->scale("x");
