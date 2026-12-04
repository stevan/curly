use v5.42;
use experimental "class";
class Shape { field $name :writer :reader = "none"; }
class Square :isa(Shape) { method side { return 3 } }
say Square->new->set_name("sq")->side;
