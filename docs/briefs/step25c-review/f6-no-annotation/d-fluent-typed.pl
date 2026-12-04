use v5.42;
use experimental "class";
class Shape { field Num $k = 1; method scale(Num $by) returns Shape { $k *= $by; return $self } }
class Square :isa(Shape) { method side { return 3 } }
say Square->new->scale(2)->side;
