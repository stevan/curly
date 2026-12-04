# What nobody gave a type refuses no method: a program with no annotation compiles as it did (T969).
use v5.42;
use experimental "class";
class Shape {
    method area { return 1 }
    sub make($class) { return $class->new }
    method twin { return __CLASS__->new }
}
class Square :isa(Shape) { method side { return 3 } }
my $debug = 0;
say Shape->new->side if $debug;
say Square->make->side;
say Square->new->twin->side;
say "ran";
