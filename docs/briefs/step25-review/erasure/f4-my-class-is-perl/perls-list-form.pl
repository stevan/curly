use v5.42;
use experimental "class";
class Point { field $n :param :reader; } my Point ($a1, $b1) = (Point->new(n => 1), Point->new(n => 2)); say $a1->n + $b1->n;
