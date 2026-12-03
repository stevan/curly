use v5.42;
use experimental "class";
class Point { field $n :param :reader; } sub make() { return 7 } my Point $p = make(); say "carried on: $p";
