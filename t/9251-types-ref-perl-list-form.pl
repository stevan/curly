# kind: refused
# perl's own list of typed variables, my CLASS (...), which runs under perl (T945); each variable has its type here.
use v5.42;
use experimental "class";
class Point { }
my Point ($a1, $b1) = (Point->new, Point->new);
