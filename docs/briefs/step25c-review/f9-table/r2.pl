use v5.42;
use experimental "class";
class Shape { method name returns Str { return "shape" } }
class Square :isa(Shape) { field $side :param; method name { return [1,2] } }
my Shape $s = Square->new(side => 3); my Str $l = $s->name;
say "ran";
