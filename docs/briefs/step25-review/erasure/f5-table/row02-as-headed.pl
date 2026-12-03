use v5.42;
class Point { field $n :param :reader; } my Point $p = Point->new(n => 3); say $p->n;
