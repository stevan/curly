use v5.42;
use experimental "class";
class Shape { method area returns Num { return 1 } }
class Square :isa(Shape) { field $side :param; method area returns Num { return $side * $side } }
my Shape $s = Square->new(side => 3); my Bool $ok = $s->area;
say "ran";
