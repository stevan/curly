# kind: refused
# No type says "what I was called on": a method that returns its class ends a chain to a subclass's methods (D384).
use v5.42;
use experimental "class";
class Shape { method me() returns Shape { return $self; } }
class Square :isa(Shape) { method side() { return 1; } }
say Square->new->me->side;
