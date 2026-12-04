use v5.42;
use experimental "class";
class Point { field $n :param :reader; } my Point $p = Point->new(n => 3); say $p->n;
