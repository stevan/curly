use v5.42;
use experimental "class";
my Point $p = 3; say $p; class Point { field $n :param :reader; }
