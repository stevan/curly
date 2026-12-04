use v5.42;
use experimental "class";
class Shape { method describe { return "side " . $self->side } method peer { return $self } }
class Square :isa(Shape) { method side { return 3 } }
say Square->new->describe;
say Square->new->peer->side;
